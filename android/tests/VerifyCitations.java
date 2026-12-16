package app.laya.offline;
import java.util.*;
public final class VerifyCitations {
    public static void main(String[] args) throws Exception {
        String quote="An exact sentence in the indexed test document with sufficient length.";
        CitationVerifier.Source a=new CitationVerifier.Source("Test A","https://example.org/a",quote,"2026-01-01","unknown");
        CitationVerifier.Source b=new CitationVerifier.Source("Test B","https://example.org/b","A different passage that does not support the claim.","2026-01-01","good_law");
        List<CitationVerifier.Source> sources=Arrays.asList(a,b);
        String valid="[Source 1] \""+quote+"\"";
        if(!CitationVerifier.verify(valid,sources).startsWith("Quote verified"))throw new AssertionError();
        if(!CitationVerifier.verify("[Source 1] "+quote,sources).startsWith("Quote verified"))throw new AssertionError();
        for(String bad:Arrays.asList("[Source 1] "+quote+" plus extra",valid.replace("1","2"),valid.replace("1","3"),valid.replace("exact","altered"),"Extra claim "+valid,valid+" Unverified","", "[Source 0]")){
            String result=CitationVerifier.verify(bad,sources);
            if(!result.startsWith("I could not verify")||result.contains("altered")||result.contains("Extra claim"))throw new AssertionError(bad);
        }
        if(!CitationVerifier.intact("abc","ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")||CitationVerifier.intact("abcd","bad"))throw new AssertionError();
        System.out.println("Quote, provenance, malformed output and hash checks passed");
    }
}
