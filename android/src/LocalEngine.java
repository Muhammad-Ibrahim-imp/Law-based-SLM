package app.laya.offline;

import android.content.Context;
import android.net.Uri;
import java.io.*;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.atomic.AtomicBoolean;
import static app.laya.offline.CitationVerifier.Source;

final class LocalEngine {
    static { System.loadLibrary("laya"); }
    interface Listener { void update(byte[] text); }
    private static native void load(String path,String adapter);
    private static native void generate(byte[] prompt,Listener listener,AtomicBoolean cancel);
    private static native void unload();

    private final Context app;
    private final File dir;
    private LayaRouter router;
    final AtomicBoolean cancel=new AtomicBoolean();

    LocalEngine(Context context) {
        app=context.getApplicationContext();
        dir=app.getNoBackupFilesDir();
    }
    String name(){return "Laya + family and criminal RFT";}
    private File custom(String domain){return new File(dir,domain+"-custom.gguf");}

    private void copy(InputStream source,File target) throws IOException {
        try(InputStream in=source;OutputStream out=new FileOutputStream(target)){
            if(in==null)throw new IOException("Cannot open model");
            byte[] buffer=new byte[1024*1024];int n;
            while((n=in.read(buffer))!=-1){
                if(cancel.get())throw new InterruptedIOException();
                out.write(buffer,0,n);
            }
        }
    }
    private File asset(String name) throws IOException {
        File target=new File(dir,"v2-"+name);
        if(!target.exists()){
            File tmp=File.createTempFile("install",".part",dir);
            try{
                copy(app.getAssets().open(name),tmp);
                Files.move(tmp.toPath(),target.toPath(),StandardCopyOption.ATOMIC_MOVE);
            }finally{tmp.delete();}
        }
        return target;
    }

    void select(String domain,Uri uri) throws IOException {
        synchronized(LocalEngine.class){
            if(uri==null){Files.deleteIfExists(custom(domain).toPath());return;}
            File tmp=File.createTempFile("candidate",".gguf",dir);
            try{
                copy(app.getContentResolver().openInputStream(uri),tmp);
                load(asset("base.gguf").getPath(),tmp.getPath());
                unload();
                Files.move(tmp.toPath(),custom(domain).toPath(),StandardCopyOption.ATOMIC_MOVE);
            }finally{tmp.delete();}
        }
    }

    private String specialist(String domain,String q) throws Exception {
        List<Source> sources=LegalIndex.search(asset("law.db"),domain,q);
        String title=domain.equals("family")?"Family law":"Criminal law";
        if(sources.isEmpty())return title+"\nNo reliable local match. Try a New York or federal statute number or a more specific legal term.";
        StringBuilder request=new StringBuilder("<|im_start|>system\nChoose the most relevant passage for the user's question. Return only [Source 1] or [Source 2] followed by a double-quoted exact sentence from that passage. Do not add commentary or change any words.<|im_end|>\n<|im_start|>user\n");
        int i=0;
        for(Source source:sources)request.append("[Source ").append(++i).append("] ").append(source.passage).append("\n");
        request.append("Question: ").append(q.replace("<|","< |")).append("<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n");
        File adapter=custom(domain).exists()?custom(domain):asset(domain+".gguf");
        if(cancel.get())throw new InterruptedIOException();
        final byte[][] last={new byte[0]};
        try{
            load(asset("base.gguf").getPath(),adapter.getPath());
            generate(request.toString().getBytes(StandardCharsets.UTF_8),bytes->last[0]=bytes,cancel);
        }finally{unload();}
        if(cancel.get())throw new InterruptedIOException();
        return title+(custom(domain).exists()?" (imported)":" (RFT)")+"\n"+
            CitationVerifier.verify(new String(last[0],StandardCharsets.UTF_8),sources);
    }

    String answer(String question,String override,java.util.function.Consumer<String> progress) throws Exception {
        synchronized(LocalEngine.class){
            String route=override;
            if(route.equals("auto")){
                progress.accept("Routing with Laya...");
                if(router==null)router=new LayaRouter(app.getAssets().open("bpe.json"));
                route=router.route(asset("laya.onnx"),question);
            }
            if(route.equals("none"))return "Laya found no family or criminal law question. Choose a specialist under Model to change the route.";
            List<String> answers=new ArrayList<>();
            for(String domain:new String[]{"family","criminal"}){
                if(!(route.equals("both")||route.equals(domain)))continue;
                if(cancel.get())throw new InterruptedIOException();
                progress.accept("Searching and checking "+domain+" law...");
                answers.add(specialist(domain,question));
            }
            return "NY and federal sources only\n\n"+String.join("\n\n",answers);
        }
    }
}
