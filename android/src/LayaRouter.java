package app.laya.offline;

import ai.onnxruntime.*;
import org.json.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.text.Normalizer;
import java.util.*;
import java.util.regex.*;

final class LayaRouter {
    private final Map<String,Integer> ranks=new HashMap<>();
    private final JSONObject vocab;
    private final JSONArray prefix;
    private final char[] alphabet=new char[256];
    private static final Pattern PIECE=Pattern.compile("'s|'t|'re|'ve|'m|'ll|'d| ?\\p{L}+| ?\\p{N}+| ?[^\\s\\p{L}\\p{N}]+|\\s+(?!\\S)|\\s+");

    LayaRouter(InputStream stream) throws Exception {
        ByteArrayOutputStream data=new ByteArrayOutputStream();
        byte[] buf=new byte[16384];
        try(InputStream input=stream) {
            int n;while((n=input.read(buf))!=-1)data.write(buf,0,n);
        }
        JSONObject model=new JSONObject(data.toString("UTF-8"));
        prefix=model.getJSONArray("prefix");
        vocab=model.getJSONObject("vocab");
        JSONArray merges=model.getJSONArray("merges");
        for(int i=0;i<merges.length();i++){
            JSONArray m=merges.getJSONArray(i);
            ranks.put(m.getString(0)+" "+m.getString(1),i);
        }
        int next=256;
        for(int b=0;b<256;b++)alphabet[b]=(char)((b>=33&&b<=126)||(b>=161&&b<=172)||b>=174?b:next++);
    }

    long[] encode(String question) throws Exception {
        long[] ids=new long[512];
        int size=0;
        for(int i=0;i<prefix.length();i++)ids[size++]=prefix.getLong(i);
        Matcher matcher=PIECE.matcher(Normalizer.normalize("user: "+question,Normalizer.Form.NFC));
        while(matcher.find()){
            List<String> parts=new ArrayList<>();
            byte[] bytes=matcher.group().getBytes(StandardCharsets.UTF_8);
            if(bytes.length>512)throw new IOException("Word too long");
            for(byte b:bytes)parts.add(String.valueOf(alphabet[b&255]));
            while(parts.size()>1){
                int rank=Integer.MAX_VALUE, at=-1;
                for(int j=0;j+1<parts.size();j++){
                    Integer r=ranks.get(parts.get(j)+" "+parts.get(j+1));
                    if(r!=null&&r<rank){rank=r;at=j;}
                }
                if(at<0)break;
                parts.set(at,parts.get(at)+parts.remove(at+1));
            }
            for(String part:parts){
                if(size>=511)throw new IOException("Question too long for Laya");
                ids[size++]=vocab.getLong(part);
            }
        }
        ids[size++]=50282;
        return Arrays.copyOf(ids,size);
    }

    String route(File checkpoint,String question) throws Exception {
        OrtEnvironment env=OrtEnvironment.getEnvironment();
        try(OrtSession.SessionOptions opt=new OrtSession.SessionOptions()){
            opt.setIntraOpNumThreads(3);
            opt.setOptimizationLevel(OrtSession.SessionOptions.OptLevel.NO_OPT);
            opt.addConfigEntry("session.disable_prepacking","1");
            try(OrtSession session=env.createSession(checkpoint.getPath(),opt);
                OnnxTensor ids=OnnxTensor.createTensor(env,encode(question));
                OrtSession.Result result=session.run(Collections.singletonMap("ids",ids))){
                float[][] scores=(float[][])result.get(0).getValue();
                int best=0;
                for(int i=0;i<4;i++){
                    if(!Float.isFinite(scores[i][0]))throw new IOException("Invalid route");
                    if(scores[i][0]>scores[best][0])best=i;
                }
                return new String[]{"criminal","family","both","none"}[best];
            }
        }
    }
}
