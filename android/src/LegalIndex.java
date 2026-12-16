package app.laya.offline;

import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import java.io.File;
import java.util.*;
import java.util.regex.*;
import static app.laya.offline.CitationVerifier.Source;

final class LegalIndex {
    private static final Set<String> STOP=new HashSet<>(Arrays.asList(
        ("a about after all am an and are as at be been before by can could do does did explain for from get had has have he her his how if in into is it know law legal me mean my new no of on or our out should so than that the their them they this to under use was we what when where which who why will with would you your york ny federal plain english please state need someone one").split(" ")));

    static List<Source> search(File dbFile,String domain,String question) throws Exception {
        List<Source> results=new ArrayList<>();
        Set<String> terms=new LinkedHashSet<>();
        Matcher m=Pattern.compile("[a-z0-9]{2,}").matcher(question.toLowerCase(Locale.ROOT));
        while(m.find()&&terms.size()<24)if(!STOP.contains(m.group()))terms.add(m.group());
        if(terms.isEmpty())return results;
        List<String> args=new ArrayList<>(terms);args.add(domain);
        // Promote the principal provision for broad topic searches, only among matched documents.
        String primary="";
        if(terms.contains("custody")&&(terms.contains("child")||terms.contains("joint")))
            primary="N.Y. Dom. Rel. Law \u00a7 240";
        else if(terms.contains("divorce")&&(terms.contains("grounds")||terms.size()==1))
            primary="N.Y. Dom. Rel. Law \u00a7 170";
        else if(terms.contains("bail")&&terms.size()<=2)
            primary="N.Y. Crim. Proc. Law \u00a7 520.10";
        args.add(primary);
        String sql="SELECT citation,url,body,hash,snapshot,status,SUM(score) AS relevance,COUNT(*) AS hits "+
            "FROM postings JOIN docs ON docs.id=postings.doc WHERE term IN ("+
            String.join(",",Collections.nCopies(terms.size(),"?"))+
            ") AND domain IN (?, 'both') AND state IN ('NY','federal') GROUP BY doc "+
            "HAVING SUM(score)>=3 ORDER BY citation=? DESC,COUNT(*) DESC,SUM(score) DESC,doc LIMIT 8";
        try(SQLiteDatabase db=SQLiteDatabase.openDatabase(dbFile.getPath(),null,SQLiteDatabase.OPEN_READONLY);
            Cursor c=db.rawQuery(sql,args.toArray(new String[0]))){
            Set<String> seen=new HashSet<>();
            while(c.moveToNext()&&results.size()<2){
                String text=c.getString(2);
                if(!CitationVerifier.intact(text,c.getString(3))||!seen.add(c.getString(0)))continue;
                String lower=text.toLowerCase(Locale.ROOT);
                int best=-1, start=0;
                for(int pos=0;pos<text.length();pos+=160){
                    String span=lower.substring(pos,Math.min(pos+520,lower.length()));
                    int score=0;
                    for(String term:terms)if(span.contains(term))score++;
                    if(score>best){best=score;start=pos;}
                }
                String passage=text.substring(start,Math.min(text.length(),start+520)).trim();
                results.add(new Source(c.getString(0),c.getString(1),passage,c.getString(4),c.getString(5)));
            }
        }
        return results;
    }
}
