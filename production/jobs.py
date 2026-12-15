"""Bound model work and stream its results without holding a database transaction."""

import logging
import sqlite3
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from queue import Full, Queue
from threading import Event, Lock
from time import monotonic

from .inference import InferenceError
from .storage import StorageLimit

LOG = logging.getLogger(__name__)


class AdmissionError(RuntimeError):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


class ClientGone(Exception):
    pass


class ReplyJob:
    def __init__(self):
        self.events = Queue(maxsize=64)
        self.cancelled = Event()
        self.finished = Event()
        self.deadline = monotonic() + 180

    def emit(self, event, data):
        if self.cancelled.is_set():
            raise ClientGone
        if event == "chunk" and monotonic() >= self.deadline:
            raise InferenceError("This reply took too long. Please try again with a shorter question.")
        try:
            self.events.put((event, data), timeout=5)
        except Full as error:
            raise ClientGone from error


class ReplyPool:
    def __init__(self, settings, store, models):
        self.store = store
        self.models = models
        self.max_active = settings.max_active
        self.per_user_active = settings.per_user_active
        self.max_guests = min(5, max(1, self.max_active - 1))
        self.executor = ThreadPoolExecutor(max_workers=self.max_active, thread_name_prefix="reply")
        self.lock = Lock()
        self.active = {}
        self.active_by_owner = Counter()

    def submit(self, user_id, conversation, question):
        return self._submit(("account", user_id), conversation["id"], question, conversation=conversation)

    def submit_guest(self, address, history, question, state, secondary_state=None):
        return self._submit(("guest",), address, question, history=history,
                            state=state, secondary_state=secondary_state)

    def _submit(self, owner, target, question, *, conversation=None, history=(), state=None,
                secondary_state=None):
        key = (owner, target)
        with self.lock:
            if key in self.active:
                if conversation is None:
                    raise AdmissionError(429, "Wait for the current guest reply to finish.")
                raise AdmissionError(409, "This chat already has a reply in progress.")
            if conversation is None and self.active_by_owner[owner] >= self.max_guests:
                raise AdmissionError(503, "Guest chat is busy. Try again shortly.")
            if conversation is not None and self.active_by_owner[owner] >= self.per_user_active:
                raise AdmissionError(429, "Wait for one of your replies to finish.")
            if len(self.active) >= self.max_active:
                raise AdmissionError(503, "The model is busy. Try again shortly.")
            job = ReplyJob()
            self.active[key] = job
            self.active_by_owner[owner] += 1
            try:
                self.executor.submit(self.run, key, conversation, history, question, job,
                                     state, secondary_state)
            except RuntimeError:
                self._release(key)
                raise AdmissionError(503, "The server is restarting.") from None
        return job

    def _release(self, key):
        owner, _ = key
        del self.active[key]
        self.active_by_owner[owner] -= 1
        if not self.active_by_owner[owner]:
            del self.active_by_owner[owner]

    def run(self, key, conversation, history, question, job, state=None, secondary_state=None):
        try:
            if conversation is not None:
                history = tuple((row["role"], row["text"]) for row in conversation["messages"])
            if conversation is not None:
                state = conversation.get("state")
                secondary_state = conversation.get("secondary_state")
            if hasattr(self.models, "answer_legal"):
                route, sections = self.models.answer_legal(
                    history, question, state, secondary_state, job.emit,
                )
            else:
                route, sections = self.models.answer(history, question, job.emit)
            reply = "\n\n".join(f"{part['profile']}: {part['text']}" for part in sections)
            if job.cancelled.is_set():
                raise ClientGone
            if monotonic() >= job.deadline:
                raise InferenceError("This reply took too long. Please try again.")
            conversation_id = None
            if conversation is not None:
                (_, user_id), conversation_id = key
                if not self.store.append_turn(
                    user_id, conversation_id, conversation["revision"], question, reply,
                ):
                    raise InferenceError("This chat changed while the model was replying. Reopen it and try again.")
            job.emit("done", {
                "conversation_id": conversation_id,
                "route": route,
                "reply": reply,
                "sections": sections,
            })
        except ClientGone:
            pass
        except (InferenceError, StorageLimit) as error:
            self.send_failure(job, str(error))
        except sqlite3.Error:
            LOG.error("Conversation storage failed while completing a reply.")
            self.send_failure(job, "Conversation storage is unavailable. Try again shortly.")
        except Exception as error:
            LOG.error("Reply worker failed (%s).", type(error).__name__)
            self.send_failure(job, "The reply could not be completed.")
        finally:
            with self.lock:
                self._release(key)
            job.finished.set()

    @staticmethod
    def send_failure(job, message):
        try:
            job.emit("error", {"message": message})
        except ClientGone:
            pass

    def close(self):
        with self.lock:
            for job in self.active.values():
                job.cancelled.set()
        self.executor.shutdown(wait=True)
