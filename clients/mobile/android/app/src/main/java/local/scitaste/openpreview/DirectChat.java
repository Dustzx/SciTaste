package local.scitaste.openpreview;

import android.app.AlertDialog;
import android.view.View;
import android.widget.*;
import java.io.*;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;

/** Device-only text conversation. No station, shared logs, key export or auto-resend. */
final class DirectChat {
    private final Connect host;
    private final ArrayList<JSONObject> history=new ArrayList<>();
    private static final String[] LABELS={"OpenAI · GPT-5 mini","千问 · 百炼北京"};
    private static final String[] MODELS={"gpt-5-mini","qwen-plus"};
    private static final String[] URLS={"https://api.openai.com/v1/chat/completions",
        "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"};
    private int provider;
    private String secret="";
    private AlertDialog dialog;

    DirectChat(Connect host){this.host=host;}

    void choose(){
        new AlertDialog.Builder(host).setTitle("选择 AI 平台")
            .setItems(LABELS,(d,i)->open(i)).setNegativeButton("返回",null).show();
    }
    private void open(int index){
        provider=index;
        LinearLayout page=host.column();
        int pad=host.dp(12);
        page.setPadding(pad,pad,pad,pad);
        TextView info=host.label("使用个人 API Key，按平台计费。ChatGPT 订阅请通过电脑登录 Codex。密钥只在本次对话使用。",14,Connect.INK);
        page.addView(info);
        EditText key=host.field("API Key");
        key.setSingleLine(true);key.setInputType(129);key.setSaveEnabled(false);
        key.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);
        page.addView(key,-1,-2);
        ScrollView scroll=new ScrollView(host);
        LinearLayout list=host.column();scroll.addView(list);
        page.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        list.addView(host.label("消息直接发往所选平台，随附最近 6 轮。关闭后清空本次对话。",14,Connect.PURPLE));
        TextView state=host.label("",14,Connect.PURPLE);page.addView(state);
        EditText input=host.field("输入消息…");input.setMaxLines(3);
        page.addView(input,-1,-2);
        Button submit=host.button("发送",true);
        page.addView(submit,-1,host.dp(50));
        dialog=new AlertDialog.Builder(host).setTitle(LABELS[index]).setView(page)
            .setNegativeButton("退出本次对话",null).create();
        dialog.setOnDismissListener(d->{key.setText("");secret="";history.clear();});
        dialog.show();
        dialog.getWindow().setLayout(-1,-1);
        dialog.getWindow().setSoftInputMode(android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
        submit.setOnClickListener(v->{
            String question=input.getText().toString().trim();
            String token=secret.isEmpty()?key.getText().toString().trim():secret;
            if(!token.matches("[!-~]{8,1024}")||question.isEmpty()||question.length()>8000){
                state.setText("请检查 API Key 和消息（最多 8000 字）");return;
            }
            ArrayList<JSONObject> turns=new ArrayList<>(history);
            state.setText("等待回复…");submit.setEnabled(false);key.setEnabled(false);input.setEnabled(false);
            new Thread(()->{
                String answer;
                try{answer=ask(token,question,turns);}
                catch(Exception e){answer=null;}
                final String result=answer;
                host.runOnUiThread(()->{
                    if(host.isDestroyed()||!dialog.isShowing())return;
                    submit.setEnabled(true);key.setEnabled(true);input.setEnabled(true);
                    if(result==null){
                        state.setText("未确认回复，请检查网络、密钥和额度。未自动重发。");return;
                    }
                    secret=token;key.setText("");key.setVisibility(View.GONE);info.setVisibility(View.GONE);
                    history.clear();history.addAll(turns);
                    while(history.size()>12)history.remove(0);
                    list.addView(host.label("我 · "+question,16,Connect.PURPLE));
                    TextView response=host.label(result,16,Connect.INK);response.setTextIsSelectable(true);list.addView(response);
                    state.setText("");input.setText("");
                    scroll.post(()->scroll.fullScroll(View.FOCUS_DOWN));
                });
            }).start();
        });
    }

    private String ask(String token,String text,ArrayList<JSONObject> turns)throws Exception{
        turns.add(new JSONObject().put("role","user").put("content",text));
        JSONObject payload=new JSONObject().put("model",MODELS[provider]).put("messages",new JSONArray(turns));
        HttpsURLConnection conn=(HttpsURLConnection)new URL(URLS[provider]).openConnection();
        try{
            conn.setInstanceFollowRedirects(false);conn.setUseCaches(false);
            conn.setConnectTimeout(15000);conn.setReadTimeout(150000);
            conn.setRequestMethod("POST");conn.setDoOutput(true);
            conn.setRequestProperty("Content-Type","application/json");
            conn.setRequestProperty("Authorization","Bearer "+token);
            byte[] raw=payload.toString().getBytes(StandardCharsets.UTF_8);
            conn.setFixedLengthStreamingMode(raw.length);
            try(OutputStream out=conn.getOutputStream()){out.write(raw);}
            if(conn.getResponseCode()!=200)throw new IOException();
            try(InputStream in=conn.getInputStream();ByteArrayOutputStream buf=new ByteArrayOutputStream()){
                byte[] data=new byte[8192];
                for(int n;(n=in.read(data))!=-1;){
                    if(buf.size()+n>2000000)throw new IOException();
                    buf.write(data,0,n);
                }
                JSONObject message=new JSONObject(buf.toString("UTF-8")).getJSONArray("choices").getJSONObject(0).getJSONObject("message");
                if(!(message.opt("content") instanceof String))throw new IOException();
                String answer=message.getString("content");
                if(answer.trim().isEmpty())throw new IOException();
                turns.add(new JSONObject().put("role","assistant").put("content",answer));
                return answer;
            }
        }finally{conn.disconnect();}
    }
}
