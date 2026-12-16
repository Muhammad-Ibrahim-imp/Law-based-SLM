#include <jni.h>
#include "llama.h"
#include <algorithm>
#include <memory>
#include <string>
#include <vector>

// All calls are serialized by LocalEngine.class, including across activity recreation.
static std::unique_ptr<llama_model, decltype(&llama_model_free)> model(nullptr, llama_model_free);
static llama_adapter_lora *adapter = nullptr;
static void fail(JNIEnv *env, const char *reason) {
    env->ThrowNew(env->FindClass("java/lang/IllegalStateException"), reason);
}

extern "C" JNIEXPORT void JNICALL
Java_app_laya_offline_LocalEngine_unload(JNIEnv *, jclass) { model.reset(); }

extern "C" JNIEXPORT void JNICALL
Java_app_laya_offline_LocalEngine_load(JNIEnv *env, jclass, jstring path, jstring specialist) {
    static const bool initialized = (llama_backend_init(), true);
    model.reset();
    const char *name = env->GetStringUTFChars(path, nullptr);
    if (!name) return;
    auto options = llama_model_default_params();
    options.n_gpu_layers = 0;

    try {
        model.reset(llama_model_load_from_file(name, options));
    } catch (...) { model.reset(); }
    env->ReleaseStringUTFChars(path, name);
    char arch[64] = {};
    if (!model || llama_model_meta_val_str(model.get(), "general.architecture", arch, sizeof arch) < 0 ||
            std::string(arch) != "qwen35") {
        model.reset();
        return fail(env, "Expected Qwen3.5 base");
    }
    const char *file = env->GetStringUTFChars(specialist, nullptr);
    if (!file) return;
    adapter = llama_adapter_lora_init(model.get(), file);
    env->ReleaseStringUTFChars(specialist, file);
    if (!adapter) {
        model.reset();
        fail(env, "Missing or incompatible RFT adapter");
    }
}

extern "C" JNIEXPORT void JNICALL
Java_app_laya_offline_LocalEngine_generate(JNIEnv *env, jclass, jbyteArray input, jobject listener, jobject cancel) {
    try {
        if (!model) return fail(env, "Missing model");
        const auto notify = env->GetMethodID(env->GetObjectClass(listener), "update", "([B)V");
        const auto get = env->GetMethodID(env->GetObjectClass(cancel), "get", "()Z");
        const auto vocab = llama_model_get_vocab(model.get());
        std::string prompt(env->GetArrayLength(input), 0);
        env->GetByteArrayRegion(input, 0, prompt.size(), reinterpret_cast<jbyte *>(prompt.data()));
        constexpr int window = 2048, limit = 320;
        std::vector<llama_token> ids(window - limit);
        int count = llama_tokenize(vocab, prompt.data(), prompt.size(), ids.data(), ids.size(), false, true);
        if (count <= 0) return fail(env, "Prompt too long");
        auto params = llama_context_default_params();
        params.n_ctx = window;
        params.n_batch = params.n_ubatch = 128;
        params.n_threads = params.n_threads_batch = 4;
        std::unique_ptr<llama_context, decltype(&llama_free)> ctx(
            llama_init_from_model(model.get(), params), llama_free);
        if (!ctx) return fail(env, "Insufficient memory");
        float scale = 1.0f;
        if (!adapter || llama_set_adapters_lora(ctx.get(), &adapter, 1, &scale))
            return fail(env, "Cannot activate RFT adapter");
        for (int offset = 0; offset < count; offset += 128) {
            if (env->CallBooleanMethod(cancel, get)) return;
            auto batch = llama_batch_get_one(ids.data()+offset, std::min(128, count-offset));
            if (llama_decode(ctx.get(), batch)) return fail(env, "Prompt evaluation failed");
        }
        std::unique_ptr<llama_sampler, decltype(&llama_sampler_free)> sampler(
            llama_sampler_init_greedy(), llama_sampler_free);
        std::string output;
        for (int i = 0; i < limit; ++i) {
            if (env->CallBooleanMethod(cancel, get)) return;
            auto token = llama_sampler_sample(sampler.get(), ctx.get(), -1);
            if (llama_vocab_is_eog(vocab, token)) break;
            char piece[1024];
            int n = llama_token_to_piece(vocab, token, piece, sizeof piece, 0, false);
            if (n < 0) return fail(env, "Invalid token");
            output.append(piece, n);
            if (i == limit-1) output += "\n[Response limit reached]";
            auto bytes = env->NewByteArray(output.size());
            if (!bytes) return;
            env->SetByteArrayRegion(bytes, 0, output.size(), reinterpret_cast<const jbyte *>(output.data()));
            env->CallVoidMethod(listener, notify, bytes);
            env->DeleteLocalRef(bytes);
            if (env->ExceptionCheck()) return;
            if (llama_decode(ctx.get(), llama_batch_get_one(&token, 1))) return fail(env, "Decode failed");
        }
        if (output.empty()) fail(env, "Empty reply");
    } catch (...) { fail(env, "Local inference failed"); }
}

