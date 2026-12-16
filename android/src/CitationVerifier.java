package app.laya.offline;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.regex.*;

final class CitationVerifier {
    static final class Source {
        final String citation,url,passage,date,status;
        Source(String citation,String url,String passage,String date,String status){
            this.citation=citation;this.url=url;this.passage=passage;this.date=date;this.status=status;
        }
        String render(String text) {
            return citation+"\n\u201c"+text+"\u201d\n"+url+"\nRetrieved "+date+
                ("unknown".equals(status)?" \u00b7 current status unverified":"");
        }
    }

    static boolean intact(String body,String digest) throws Exception {
        byte[] bytes=MessageDigest.getInstance("SHA-256").digest(body.getBytes(StandardCharsets.UTF_8));
        StringBuilder hex=new StringBuilder();
        for(byte b:bytes)hex.append(String.format(Locale.ROOT,"%02x",b&255));
        return hex.toString().equals(digest);
    }

    // Never render free-form legal assertions or model-authored citations.
    static String verify(String candidate,List<Source> sources) {
        Matcher match=Pattern.compile("(?s)^\\[Source ([1-3])\\]\\s+(.{40,702})$").matcher(candidate.trim());
        if(match.matches()){
            int i=Integer.parseInt(match.group(1))-1;
            String quote=match.group(2).trim();
            if((quote.startsWith("\"")&&quote.endsWith("\""))||
               (quote.startsWith("\u201c")&&quote.endsWith("\u201d")))
                quote=quote.substring(1,quote.length()-1);
            if(quote.length()>=40 && quote.length()<=700 && i<sources.size()
                    && sources.get(i).passage.contains(quote))
                return "Quote verified against the local source\n\n"+sources.get(i).render(quote);
        }
        StringBuilder result=new StringBuilder("I could not verify the generated answer. Relevant source excerpts follow.");
        for(Source s:sources)result.append("\n\n").append(s.render(s.passage));
        return result.toString();
    }
}
