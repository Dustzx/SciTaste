package local.scitaste.openpreview;

import android.app.Dialog;
import android.graphics.*;
import android.view.*;
import android.widget.*;
import static local.scitaste.openpreview.Connect.*;

final class Guide extends Dialog {
    final Connect host;
    final boolean first;
    int step;
    Guide(Connect c, boolean automatic){
        super(c,android.R.style.Theme_Material_Light_NoActionBar);
        host=c;first=automatic;
        setOwnerActivity(c);
        setCanceledOnTouchOutside(false);
        getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR|View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);
        getWindow().setStatusBarColor(BG);getWindow().setNavigationBarColor(BG);
        setOnCancelListener(d->{if(first)host.finish();});
    }
    void open(int index){render(index);show();}
    void done(){
        host.getSharedPreferences("guide",0).edit().putBoolean("qrSeen",true).apply();
        dismiss();
    }
    @Override public void onBackPressed(){
        if(step>0)render(step-1);
        else super.onBackPressed();
    }
    int dp(int n){return host.dp(n);}
    TextView text(String s,int size,int color,boolean bold){
        TextView t=host.label(s,size,color);
        if(bold)t.setTypeface(Typeface.DEFAULT_BOLD);
        return t;
    }
    void render(int index){
        step=index;
        LinearLayout root=host.column();
        root.setBackgroundColor(BG);
        root.setPadding(dp(22),dp(16),dp(22),dp(22));
        root.setOnApplyWindowInsetsListener((v,insets)->{
            Insets i=insets.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());
            v.setPadding(dp(22)+i.left,dp(12)+i.top,dp(22)+i.right,dp(20)+i.bottom);
            return insets;
        });
        LinearLayout top=new LinearLayout(host);top.setGravity(Gravity.CENTER_VERTICAL);
        ImageView icon=new ImageView(host);icon.setImageResource(R.drawable.icon);
        top.addView(icon,dp(30),dp(30));
        top.addView(text("  SciTaste Open",18,INK,true),new LinearLayout.LayoutParams(0,-2,1));
        Button skip=host.button(first?"跳过":"关闭",false);
        skip.setBackgroundColor(BG);skip.setOnClickListener(v->done());
        top.addView(skip);root.addView(top);
        ScrollView scroll=new ScrollView(host);scroll.setFillViewport(true);
        root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        LinearLayout body=host.column();body.setGravity(Gravity.CENTER_VERTICAL);
        scroll.addView(body);
        body.addView(new Diagram(host,index),-1,dp(184));
        String[] stage={"电脑端","手机端"};
        String[] title={"在电脑上启动 SciTaste","扫码连接电脑"};
        String[] desc={"在电脑上打开 SciTaste Station，浏览器会自动显示二维码。使用时请保持电脑端运行。",
            "只扫描自己电脑上的二维码。手机会自动选择可用连接。配对后，先在「本地演示」试发一条消息。"};
        String[] hint={"如果没有自动打开，请用浏览器打开启动窗口显示的本机链接。",
            "二维码三分钟内有效，仅可使用一次。未使用就过期时，刷新电脑页面即可。"};
        TextView tag=text("0"+(index+1)+"  /  02     "+stage[index],14,PURPLE,true);
        tag.setPadding(0,dp(24),0,0);body.addView(tag);
        TextView heading=text(title[index],25,INK,true);
        heading.setAccessibilityHeading(true);body.addView(heading);
        body.addView(text(desc[index],16,INK,false));
        TextView tip=text(hint[index],14,0xff514763,false);
        tip.setPadding(dp(15),dp(13),dp(15),dp(13));host.bg(tip,-1);body.addView(tip,-1,-2);
        LinearLayout bar=new LinearLayout(host);bar.setPadding(0,dp(14),0,0);
        if(index>0){
            Button prev=host.button("上一步",false);prev.setOnClickListener(v->render(index-1));
            LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-2,dp(54));lp.rightMargin=dp(10);
            bar.addView(prev,lp);
        }
        Button next=host.button(index<1?"下一步":(first?"扫码连接电脑":"完成"),true);
        next.setOnClickListener(v->{if(index<1)render(index+1);else{done();if(first)host.scan();}});
        bar.addView(next,new LinearLayout.LayoutParams(0,dp(54),1));
        root.addView(bar);setContentView(root);
        root.requestApplyInsets();
    }

    static final class Diagram extends View {
        final int step;
        final Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG);
        Diagram(Connect c,int step){super(c);this.step=step;}
        void box(Canvas c,float x,float y,float w,float h,float r,int color){
            paint.setColor(color);c.drawRoundRect(x,y,x+w,y+h,r,r,paint);
        }
        protected void onDraw(Canvas c){
            float scale=Math.min(getWidth()/320f,getHeight()/184f);
            c.translate((getWidth()-320*scale)/2,(getHeight()-184*scale)/2);c.scale(scale,scale);
            int lime=0xffd3fa90,deep=0xff392263;
            box(c,0,0,320,184,24,LIGHT);
            paint.setColor(0xffddcef9);c.drawCircle(158,92,82,paint);
            if(step==0){
                box(c,68,31,184,111,10,deep);box(c,76,40,168,94,6,PURPLE);
                box(c,53,141,214,10,5,deep);box(c,144,141,32,4,2,LIGHT);
                paint.setTextSize(20);paint.setTypeface(Typeface.MONOSPACE);paint.setColor(lime);
                c.drawText("> SciTaste",94,82,paint);
                box(c,94,98,86,6,3,-1);box(c,187,98,22,6,3,lime);
            }else if(step==1){
                box(c,41,55,134,76,10,deep);box(c,32,130,152,8,4,deep);
                paint.setTextSize(17);paint.setTypeface(Typeface.MONOSPACE);paint.setColor(lime);
                for(int y=0;y<7;y++)for(int x=0;x<7;x++)
                    if((x*3+y*5+x*y)%7<4)box(c,87+x*6,72+y*6,5,5,0,lime);
                box(c,207,27,71,132,14,deep);box(c,213,34,59,118,10,-1);
                box(c,219,80,47,22,5,lime);
                for(int x=182;x<254;x+=11)box(c,x,88,6,6,3,PURPLE);
            }else{
                box(c,105,33,157,53,17,PURPLE);box(c,244,65,18,26,5,PURPLE);
                box(c,127,56,109,7,3,-1);
                box(c,51,95,160,58,17,-1);box(c,51,131,18,26,5,-1);
                box(c,67,110,28,28,14,lime);box(c,107,114,82,6,3,deep);box(c,107,127,53,6,3,PURPLE);
            }
        }
    }
}
