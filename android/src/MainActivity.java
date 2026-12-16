package app.laya.offline;

import android.app.*;
import android.os.Bundle;
import android.content.Intent;
import android.net.Uri;
import android.graphics.*;
import android.graphics.drawable.GradientDrawable;
import android.view.*;
import android.widget.*;
import android.text.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.*;

public final class MainActivity extends Activity {
    private static final int NAVY=0xff162333, PAPER=0xfffaf8f2, MUTED=0xff526171;
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private LocalEngine engine;
    private LinearLayout feed;
    private EditText input;
    private ScrollView scroll;
    private Button send, models, clear;
    private TextView status;
    private boolean busy;
    private String route="auto";
    private String changing="family";
    private boolean empty;

    private int dp(int n) { return Math.round(n*getResources().getDisplayMetrics().density); }
    private LinearLayout row(boolean vertical) {
        LinearLayout l=new LinearLayout(this);
        l.setOrientation(vertical?LinearLayout.VERTICAL:LinearLayout.HORIZONTAL);
        l.setGravity(Gravity.CENTER_VERTICAL);
        return l;
    }
    private TextView label(String text,int size,int color) {
        TextView v=new TextView(this);
        v.setText(text); v.setTextSize(size); v.setTextColor(color);
        v.setLineSpacing(dp(3),1);
        return v;
    }
    private GradientDrawable shape(int color) {
        GradientDrawable d=new GradientDrawable();
        d.setColor(color); d.setCornerRadius(dp(14)); return d;
    }
    private Button button(String title,View.OnClickListener action) {
        Button b=new Button(this);
        b.setText(title); b.setAllCaps(false); b.setTextSize(15);
        b.setTextColor(NAVY); b.setBackgroundResource(android.R.drawable.list_selector_background);
        b.setMinHeight(dp(48)); b.setPadding(dp(12),0,dp(12),0);
        b.setOnClickListener(action); return b;
    }
    private LinearLayout.LayoutParams flexible() { return new LinearLayout.LayoutParams(0,-2,1); }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        engine=new LocalEngine(this);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_SECURE,WindowManager.LayoutParams.FLAG_SECURE);
        LinearLayout root=row(true);
        root.setBackgroundColor(PAPER);
        if (android.os.Build.VERSION.SDK_INT>=30) getWindow().setDecorFitsSystemWindows(false);
        root.setOnApplyWindowInsetsListener((v,w)->{
            int top=w.getSystemWindowInsetTop(), bottom=w.getSystemWindowInsetBottom();
            if (android.os.Build.VERSION.SDK_INT>=30) {
                Insets i=w.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.ime()|WindowInsets.Type.displayCutout());
                top=i.top; bottom=i.bottom;
            }
            v.setPadding(dp(16)+w.getSystemWindowInsetLeft(),top+dp(8),dp(16)+w.getSystemWindowInsetRight(),bottom+dp(8));
            return w;
        });
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR|View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);
        getWindow().setStatusBarColor(PAPER); getWindow().setNavigationBarColor(PAPER);
        LinearLayout bar=row(false);
        ImageView mark=new ImageView(this); mark.setImageResource(app.laya.offline.R.drawable.laya);
        bar.addView(mark,dp(34),dp(34));
        TextView brand=label("  Laya",25,NAVY); brand.setTypeface(Typeface.SERIF);
        bar.addView(brand,flexible());
        clear=button("New chat",v->welcome()); bar.addView(clear);
        models=button("Model",v->modelMenu()); bar.addView(models);
        root.addView(bar,-1,-2);
        status=label("",13,MUTED); root.addView(status,-1,-2);
        scroll=new ScrollView(this); feed=row(true); feed.setGravity(Gravity.TOP);
        scroll.addView(feed); root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        LinearLayout composer=row(false);
        input=new EditText(this); input.setHint("Ask a legal question"); input.setTextColor(NAVY);
        input.setHintTextColor(MUTED); input.setMaxLines(4); input.setMinHeight(dp(52));
        input.setInputType(InputType.TYPE_CLASS_TEXT|InputType.TYPE_TEXT_FLAG_MULTI_LINE|InputType.TYPE_TEXT_FLAG_CAP_SENTENCES|InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        input.setFilters(new InputFilter[]{new InputFilter.LengthFilter(1800)});
        input.setPadding(dp(12),dp(10),dp(12),dp(10)); input.setBackground(shape(Color.WHITE));
        composer.addView(input,flexible());
        send=button("Ask",v->{if(busy) engine.cancel.set(true); else ask();});
        send.setBackground(shape(NAVY)); send.setTextColor(Color.WHITE);
        composer.addView(send); root.addView(composer,-1,-2);
        TextView note=label("AI can be wrong. Verify with a qualified lawyer.",12,MUTED);
        note.setGravity(Gravity.CENTER); note.setPadding(0,dp(6),0,0); root.addView(note,-1,-2);
        setContentView(root); welcome();
    }

    private void welcome() {
        empty=true; feed.removeAllViews(); input.setText(""); ready();
        TextView title=label("Legal questions in plain language",31,NAVY);
        title.setTypeface(Typeface.SERIF); title.setPadding(0,dp(36),0,dp(14)); feed.addView(title);
        feed.addView(label("Search New York and federal sources offline. Each question is routed separately. Quotes are checked against the stored text. Current law may differ.",16,MUTED));
        for(String q:new String[]{"What does joint custody mean?","What are the grounds for divorce?","What are the degrees of burglary?"}) {
            Button suggestion=button(q,v->{input.setText(q);input.setSelection(q.length());input.requestFocus();});
            suggestion.setGravity(Gravity.START|Gravity.CENTER_VERTICAL); suggestion.setBackground(shape(0xffeeeae0));
            LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,-2);p.topMargin=dp(12);
            feed.addView(suggestion,p);
        }
    }
    private void ready() {
        busy=false; send.setText("Ask"); models.setEnabled(true); clear.setEnabled(true);
        status.setText("On device  \u00b7  "+(route.equals("auto")?"Laya routing":route)+"  \u00b7  NY + federal");
    }
    private void start(String message) {
        busy=true; engine.cancel.set(false); send.setText("Stop"); models.setEnabled(false);
        clear.setEnabled(false); status.setText(message);
    }
    private TextView message(String text,boolean user) {
        TextView view=label(text,17,user?Color.WHITE:NAVY);
        view.setTextIsSelectable(true); view.setBackground(shape(user?NAVY:Color.WHITE));
        view.setPadding(dp(14),dp(12),dp(14),dp(12));
        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,-2);
        p.setMargins(user?dp(25):0,dp(12),user?0:dp(10),dp(4));feed.addView(view,p);
        bottom(); return view;
    }
    private void bottom(){scroll.post(()->scroll.fullScroll(View.FOCUS_DOWN));}
    private void ask() {
        String q=input.getText().toString().trim();
        if(q.isEmpty())return;
        if(empty){feed.removeAllViews();empty=false;}
        input.setText("");message(q,true);
        TextView answer=message("Preparing local sources...",false);
        start("Checking local sources...");
        worker.execute(()->{
            try{
                String reply=engine.answer(q,route,text->runOnUiThread(()->status.setText(text)));
                runOnUiThread(()->{answer.setText(engine.cancel.get()?"Stopped.":reply);ready();bottom();});
            }catch(Exception e){
                runOnUiThread(()->{answer.setText(engine.cancel.get()?"Stopped.":"Could not complete local verification. Try a shorter question, check storage or restore the bundled specialist.");ready();});
            }
        });
    }
    private void modelMenu() {
        String[] choices={"Automatic (Laya)","Family law","Criminal law","Both specialists","Manage family adapter","Manage criminal adapter","Licenses"};
        new AlertDialog.Builder(this).setTitle("Routing and models").setItems(choices,(dialog,i)->{
            if(i<4){route=new String[]{"auto","family","criminal","both"}[i];ready();}
            else if(i==6)licenses();
            else{
                changing=i==4?"family":"criminal";
                new AlertDialog.Builder(this).setTitle("Change "+changing+" specialist")
                    .setMessage("Import a trusted Qwen3.5-2B GGUF LoRA adapter with the complete training chain. Replacing a specialist clears this chat.")
                    .setPositiveButton("Import",(d,j)->startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"),1))
                    .setNegativeButton("Restore bundled",(d,j)->change(null)).show();
            }
        }).show();
    }
    private void licenses() {
        StringBuilder text=new StringBuilder();
        for(String name:new String[]{"Qwen-LICENSE.txt","llama-LICENSE.txt","ORT-LICENSE.txt"}) {
            try(BufferedReader r=new BufferedReader(new InputStreamReader(getAssets().open(name)))) {
                String line;while((line=r.readLine())!=null)text.append(line).append('\n');
            } catch(IOException ignored) { text.append(name); }
        }
        new AlertDialog.Builder(this).setTitle("Qwen3.5, llama.cpp and ONNX Runtime").setMessage(text).setPositiveButton("Close",null).show();
    }
    @Override protected void onActivityResult(int code,int result,Intent data) {
        super.onActivityResult(code,result,data);
        if(code==1 && result==RESULT_OK && data!=null && data.getData()!=null)change(data.getData());
    }
    private void change(Uri uri) {
        start("Checking model\u2026");
        worker.execute(()->{
            try {engine.select(changing,uri);runOnUiThread(this::welcome);}
            catch(Exception e){runOnUiThread(()->{ready();Toast.makeText(this,"Model unchanged. Check file compatibility and free space.",Toast.LENGTH_LONG).show();});}
        });
    }
    @Override protected void onDestroy() {
        engine.cancel.set(true);worker.shutdown();super.onDestroy();
    }
}
