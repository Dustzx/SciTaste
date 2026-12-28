package org.scitaste.community;

import android.app.*;
import android.content.*;
import android.graphics.*;
import android.util.Base64;
import java.util.ArrayList;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.text.InputFilter;
import android.view.*;
import android.widget.*;
import org.json.*;
import java.util.UUID;
import java.util.function.Consumer;

public final class FeatureBoard extends Dialog {
    public interface Transport { void send(JSONObject query, Consumer<JSONObject> success, Consumer<String> error); }
    private static final int PURPLE=0xff603cb0,INK=0xff271d39,MUTED=0xff71687e,TINT=0xffeee8fc;
    private static final String[] TARGETS={"双端","Open","原版","工作站"};
    final Activity ctx;
    final Transport api;
    final SharedPreferences drafts;
    LinearLayout rows;
    TextView notice;
    Button popular,recent;
    ScrollView scroll;
    boolean busy,newest,online;
    String member="";
    int page;
    JSONObject snapshot;
    public FeatureBoard(Activity owner,String scope,Transport t){
        super(owner,android.R.style.Theme_Material_Light_NoActionBar);
        setOwnerActivity(owner);ctx=owner;api=t;drafts=ctx.getSharedPreferences("feature_drafts_"+scope,0);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR|View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);
        LinearLayout root=box(false);
        root.setBackgroundColor(0xfff7f5fb);
        root.setOnApplyWindowInsetsListener((v,i)->{
            android.graphics.Insets b=i.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());
            v.setPadding(dp(16)+b.left,dp(10)+b.top,dp(10)+b.right,dp(8)+b.bottom);
            return i;
        });
        LinearLayout bar=box(true);root.addView(bar);
        bar.addView(button("‹ 返回",false,v->dismiss()));
        grow(bar,text("功能共创榜",20,INK,true));
        bar.addView(button("＋ 提案",true,v->compose()));
        LinearLayout filters=box(true);root.addView(filters);
        popular=button("热门",true,v->order(false));recent=button("最新",false,v->order(true));
        filters.addView(popular);filters.addView(recent);
        grow(filters,text("",12,INK,false));
        filters.addView(button("如何贡献",false,v->help()));
        notice=text("正在同步…",13,MUTED,false);root.addView(notice);
        notice.setOnClickListener(v->{if(!busy){page=0;load();}});
        scroll=new ScrollView(ctx);rows=box(false);scroll.addView(rows);
        root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));setContentView(root);
        scroll.setOnScrollChangeListener((v,x,y,ox,oy)->checkScroll());
        setOnShowListener(d->load());
    }
    int dp(int n){return Math.round(ctx.getResources().getDisplayMetrics().density*n);}
    void grow(LinearLayout parent,View child){parent.addView(child,new LinearLayout.LayoutParams(0,-2,1));}
    LinearLayout box(boolean horizontal){
        LinearLayout l=new LinearLayout(ctx);l.setOrientation(horizontal?LinearLayout.HORIZONTAL:LinearLayout.VERTICAL);
        if(horizontal)l.setGravity(Gravity.CENTER_VERTICAL);return l;
    }
    TextView text(String body,int size,int color,boolean bold){
        TextView t=new TextView(ctx);t.setText(body);t.setTextColor(color);t.setTextSize(size);
        t.setLineSpacing(dp(3),1);t.setPadding(dp(7),dp(7),dp(7),dp(7));
        if(bold)t.setTypeface(Typeface.DEFAULT_BOLD);return t;
    }
    void rounded(View v,int color){
        GradientDrawable bg=new GradientDrawable();bg.setCornerRadius(dp(17));bg.setColor(color);v.setBackground(bg);
    }
    void tint(Button b,boolean primary){
        rounded(b,primary?PURPLE:TINT);b.setTextColor(primary?-1:PURPLE);
    }
    Button button(String title,boolean primary,View.OnClickListener click){
        Button b=new Button(ctx);b.setAllCaps(false);b.setText(title);b.setTextSize(14);
        b.setMinWidth(0);b.setMinimumWidth(0);b.setMinimumHeight(dp(42));b.setMinHeight(dp(42));
        b.setPadding(dp(13),dp(6),dp(13),dp(6));tint(b,primary);
        b.setOnClickListener(click);
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-2,-2);
        lp.setMargins(0,dp(5),dp(6),dp(5));b.setLayoutParams(lp);return b;
    }
    void toast(String s){Toast.makeText(ctx,s,Toast.LENGTH_LONG).show();}
    static JSONObject json(Object... args){
        JSONObject o=new JSONObject();
        try{for(int i=0;i<args.length;i+=2)o.put((String)args[i],args[i+1]);}
        catch(JSONException e){throw new IllegalArgumentException(e);}
        return o;
    }
    void order(boolean change){
        if(busy)return;
        newest=change;page=0;load();
    }
    void load(){request(json("action","list"),null);}
    void request(JSONObject data,Runnable ok){
        if(busy){toast("正在同步，请稍候");return;}
        if(ok!=null)page=0;
        busy=true;notice.setText("正在同步…");
        try{if(snapshot!=null)data.put("actor",snapshot.optLong("actor"));data.put("order",newest?"new":"hot").put("page",page);}
        catch(JSONException e){busy=false;return;}
        api.send(data,result->{
            busy=false;if(!isShowing())return;
            if(!result.has("items")){offline();return;}
            if(page>0&&snapshot!=null&&"list".equals(data.optString("action"))){
                JSONArray previous=snapshot.optJSONArray("items"),next=result.optJSONArray("items");
                java.util.HashSet<Long> ids=new java.util.HashSet<>();
                for(int j=0;j<previous.length();j++)ids.add(previous.optJSONObject(j).optLong("id"));
                for(int j=0;j<next.length();j++)if(ids.add(next.optJSONObject(j).optLong("id")))previous.put(next.optJSONObject(j));
                try{result.put("items",previous);}catch(JSONException ignored){}
            }
            online=true;snapshot=result;member=result.optString("member");
            if(ok!=null)ok.run();render(result);
        },msg->{
            busy=false;if(!isShowing())return;
            if(ok!=null)toast(msg+"，请刷新核对");
            offline();
        });
    }
    void offline(){
        online=false;member="";
        if(snapshot!=null){page=snapshot.optInt("page");render(snapshot);return;}
        JSONArray samples=new JSONArray();
        render(json("items",samples));
    }
    boolean canWrite(){
        if(online&&!member.isEmpty())return true;
        toast(online?"请先登录社区":"尚未连接社区，可以先保存提案草稿");return false;
    }
    void render(JSONObject state){
        int y=page==0?0:scroll.getScrollY();more=state.optBoolean("more");visibleImages.clear();rows.removeAllViews();tint(popular,!newest);tint(recent,newest);
        boolean preview=!online&&snapshot==null;
        notice.setText((online?(member.isEmpty()?"访客 · 登录后可投票":member+" · 每项一票，可撤回"):
            (preview?"离线示例 · 未参与排名":"上次结果 · 暂不可投票"))+"    点击重试或刷新");
        JSONArray items=state.optJSONArray("items");
        for(int i=0;i<items.length();i++){
            JSONObject f=items.optJSONObject(i);boolean mine=f.optInt("mine")==1;
            JSONArray prs=f.optJSONArray("prs");int count=prs==null?0:prs.length();
            String stage=f.optString("status","示例");
            LinearLayout card=box(false);rounded(card,-1);card.setPadding(dp(10),dp(10),dp(6),dp(8));
            String rank=preview?"示例":newest?"#"+f.optInt("id"):"第 "+(i+1)+" 名";
            card.addView(text(rank+"   ·   "+f.optString("target")+(preview?"":"   ·   "+stage)+(count>0?"   ·   有 PR":""),13,PURPLE,true));
            gallery(card,f);
            card.addView(text(f.optString("title"),18,INK,true));
            TextView desc=text(f.optString("body"),14,MUTED,false);desc.setMaxLines(3);
            desc.setEllipsize(android.text.TextUtils.TruncateAt.END);card.addView(desc);
            LinearLayout footer=box(true);
            if(!preview){
                TextView who=text(f.optString("author"),12,MUTED,false);who.setSingleLine(true);grow(footer,who);
                Button vote=button((mine?"已支持 ":"支持 ")+f.optInt("score"),mine,v->{
                    if(canWrite())request(json("action","vote","id",f.optInt("id"),"support",!mine),()->toast(mine?"已撤票":"已支持"));
                });
                if(stage.equals("已合并")){vote.setText(f.optInt("score")+" 票");vote.setEnabled(false);}
                footer.addView(vote);
            }
            footer.addView(button(preview?"写提案":"查看详情",false,v->{if(preview)compose();else detail(f);}));
            card.addView(footer);
            LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);lp.bottomMargin=dp(12);lp.rightMargin=dp(6);
            rows.addView(card,lp);
        }
        if(!more)sample();
        scroll.post(()->{scroll.scrollTo(0,y);checkScroll();});
    }
    public static final int PICK=5273;
    Consumer<Intent> picker;
    public void picked(int result,Intent data){
        Consumer<Intent> cb=picker;picker=null;
        if(result==Activity.RESULT_OK&&data!=null&&cb!=null&&isShowing())cb.accept(data);
    }
    String encode(Uri uri)throws Exception{
        if(uri==null||!"content".equals(uri.getScheme()))throw new IllegalArgumentException();
        Bitmap src=ImageDecoder.decodeBitmap(ImageDecoder.createSource(ctx.getContentResolver(),uri),(decoder,info,source)->{
            decoder.setAllocator(ImageDecoder.ALLOCATOR_SOFTWARE);
            int w=info.getSize().getWidth(),h=info.getSize().getHeight();
            float s=Math.min(1f,1440f/Math.max(w,h));
            decoder.setTargetSize(Math.max(1,Math.round(w*s)),Math.max(1,Math.round(h*s)));
        });
        Bitmap pic=Bitmap.createBitmap(src.getWidth(),src.getHeight(),Bitmap.Config.ARGB_8888);
        pic.setHasAlpha(false);Canvas c=new Canvas(pic);c.drawColor(Color.WHITE);c.drawBitmap(src,0,0,null);
        for(int quality:new int[]{84,68,48,42}){
            if(quality==42)pic=Bitmap.createScaledBitmap(pic,Math.max(1,pic.getWidth()/2),Math.max(1,pic.getHeight()/2),true);
            java.io.ByteArrayOutputStream b=new java.io.ByteArrayOutputStream();
            if(pic.compress(Bitmap.CompressFormat.WEBP_LOSSY,quality,b)&&b.size()<=225000)
                return cleanWebp(b.toByteArray());
        }
        throw new IllegalArgumentException();
    }
    // Android may attach an ICC profile. Keep only the flattened lossy frame.
    String cleanWebp(byte[] raw){
        java.nio.ByteBuffer buf=java.nio.ByteBuffer.wrap(raw).order(java.nio.ByteOrder.LITTLE_ENDIAN);
        for(int i=12;i<=raw.length-8;){
            int n=buf.getInt(i+4);
            if(n<=0||n>raw.length-i-8)break;
            int end=i+8+n+(n&1);
            if(buf.getInt(i)==0x20385056&&end<=raw.length){
                byte[] out=new byte[12+end-i];
                System.arraycopy(raw,0,out,0,12);
                java.nio.ByteBuffer.wrap(out).order(java.nio.ByteOrder.LITTLE_ENDIAN).putInt(4,out.length-8);
                System.arraycopy(raw,i,out,12,end-i);
                return Base64.encodeToString(out,Base64.NO_WRAP);
            }
            i=end;
        }
        throw new IllegalArgumentException();
    }
    Bitmap decode(String s,int scale){
        byte[] bytes=Base64.decode(s,Base64.DEFAULT);
        BitmapFactory.Options opts=new BitmapFactory.Options();opts.inSampleSize=scale;
        return BitmapFactory.decodeByteArray(bytes,0,bytes.length,opts);
    }
    void zoom(Bitmap image){
        ImageView large=new ImageView(ctx);large.setScaleType(ImageView.ScaleType.FIT_CENTER);
        large.setImageBitmap(image);
        Dialog dialog=new Dialog(ctx,android.R.style.Theme_Material_NoActionBar);
        dialog.setContentView(large);large.setOnClickListener(v->dialog.dismiss());dialog.show();
    }
    final java.util.ArrayList<Runnable> visibleImages=new java.util.ArrayList<>();
    boolean more;
    void checkScroll(){
        for(Runnable r:visibleImages)r.run();
        if(online&&more&&!busy&&rows.getHeight()>0&&scroll.getScrollY()+scroll.getHeight()+dp(120)>=rows.getHeight()){
            page++;load();
        }
    }
    void gallery(LinearLayout parent,JSONObject post){
        int n=Math.min(3,post.optInt("photos"));if(n<1)return;
        LinearLayout strip=box(true);rounded(strip,0xfff1eef9);
        parent.addView(strip,new LinearLayout.LayoutParams(-1,dp(n==1?210:248)));
        for(int i=0;i<n;i++){
            int index=i;
            ImageView tile=new ImageView(ctx);tile.setPadding(dp(3),dp(6),dp(3),dp(6));
            tile.setContentDescription("预览配图 "+(i+1));tile.setScaleType(ImageView.ScaleType.FIT_CENTER);
            strip.addView(tile,new LinearLayout.LayoutParams(0,-1,1));
            if(post.optBoolean("sample")){
                try(java.io.InputStream in=ctx.getAssets().open(index==0?"proposal-before.png":"proposal-after.png")){
                    Bitmap image=BitmapFactory.decodeStream(in);
                    tile.setImageBitmap(image);tile.setOnClickListener(v->zoom(image));
                }catch(java.io.IOException e){tile.setContentDescription("示例图片不可用");}
            }else{
                Runnable load=new Runnable(){
                    boolean started;
                    public void run(){
                        if(started||!tile.getLocalVisibleRect(new Rect()))return;
                        started=true;
                        api.send(json("action","image","id",post.optLong("id"),"index",index),r->{
                            if(!tile.isAttachedToWindow())return;
                            String encoded=r.optString("image");
                            try{
                                Bitmap preview=decode(encoded,2);
                                if(preview==null)throw new IllegalArgumentException();
                                tile.setImageBitmap(preview);tile.setOnClickListener(v->zoom(decode(encoded,1)));
                            }catch(IllegalArgumentException e){failed();}
                        },e->failed());
                    }
                    void failed(){
                        tile.setImageResource(android.R.drawable.ic_popup_sync);
                        tile.setContentDescription("重试加载图片");
                        tile.setOnClickListener(v->{started=false;run();});
                    }
                };
                visibleImages.add(load);
            }
        }
    }
    void sample(){
        LinearLayout card=box(false);rounded(card,-1);card.setPadding(dp(10),dp(6),dp(10),dp(10));
        card.addView(text("AI 示例    /    SciTaste Open 0.3    ·    不计票",13,PURPLE,true));
        gallery(card,json("photos",2,"sample",true));
        LinearLayout captions=box(true);
        for(String label:new String[]{"投票前","投票后"}){
            TextView caption=text(label,12,MUTED,false);caption.setGravity(Gravity.CENTER);grow(captions,caption);
        }
        card.addView(captions);
        card.addView(text("只点了一次支持，怎么就排第一了？",18,INK,true));
        card.addView(text("我给「新的助手适配器」投了一票。两项现在都是 1 票，较新的提案排在前面。再点「已支持」就能撤回。",15,INK,false));
        card.addView(text("建议在同票时标明排序原因。上图来自模拟器隔离测试，排序已验证，提示文案尚未实现。",14,MUTED,false));
        card.addView(button("复制 AI 提案模板",false,v->copyPrompt()));
        rows.addView(card);
    }
    void copyPrompt(){
        String prompt="请为 SciTaste 共创榜写一篇功能提案。只输出 JSON，字段为 title（56 字内）、target（双端、原版、Open、工作站四选一）、body（1000 字内，以【AI 整理】开头）、pr（无真实 GitHub PR 时留空字符串）。用第一人称描述具体场景与问题、改动、使用和复现步骤、每张配图说明、实测版本和结果、未验证项、权限影响以及想请社区回答的问题。没有证据就写待验证，不编造数据或链接。请我手动附 1 至 3 张已脱敏的前后对照图或标注为设计稿的示意图，不要代发。";
        ctx.getSystemService(ClipboardManager.class).setPrimaryClip(ClipData.newPlainText("SciTaste",prompt));toast("已复制，可交给 AI 填写");
    }
    void thumbs(LinearLayout row,ArrayList<String> photos){
        row.removeAllViews();
        for(int i=0;i<photos.size();i++){
            int index=i;String s=photos.get(i);LinearLayout cell=box(false);
            ImageView im=new ImageView(ctx);im.setImageBitmap(decode(s,4));im.setOnClickListener(v->zoom(decode(s,1)));
            cell.addView(im,new LinearLayout.LayoutParams(-1,dp(92)));
            cell.addView(button("移除",false,v->{photos.remove(index);thumbs(row,photos);}));
            grow(row,cell);
        }
    }
    void help(){
        new AlertDialog.Builder(ctx).setTitle("参与 SciTaste 开发")
            .setMessage("1  提出希望解决的问题，或展示已完成的改进。\n\n2  从源码创建分支，按 CONTRIBUTING.md 开发并测试。\n\n3  在项目仓库提交 PR，注明提案编号。回到详情关联 PR。\n\n4  按支持票排序，同票时新提案在前。维护者检查兼容性、权限和测试后决定是否合并。\n\n应用不会下载或运行社区代码。")
            .setPositiveButton("知道了",null).show();
    }
    EditText edit(String hint,int max){
        EditText f=new EditText(ctx);f.setHint(hint);f.setTextSize(16);f.setTextColor(INK);
        f.setHintTextColor(MUTED);f.setFilters(new InputFilter[]{new InputFilter.LengthFilter(max)});
        return f;
    }
    void compose(){
        LinearLayout body=box(false);body.setPadding(dp(20),dp(6),dp(20),0);
        Spinner target=new Spinner(ctx);target.setAdapter(new ArrayAdapter<String>(ctx,android.R.layout.simple_spinner_dropdown_item,TARGETS));
        target.setSelection(drafts.getInt("target",0));body.addView(target);
        EditText title=edit("功能名称",56),desc=edit("解决什么问题？如何使用和验收？",1000),pr=edit("GitHub PR 链接（可选）",240);
        title.setText(drafts.getString("title",""));desc.setText(drafts.getString("body",""));pr.setText(drafts.getString("pr",""));
        desc.setMinLines(4);desc.setGravity(Gravity.TOP);body.addView(title);body.addView(desc);body.addView(pr);
        ArrayList<String> photos=new ArrayList<>();
        try{JSONArray a=new JSONArray(drafts.getString("photos","[]"));for(int i=0;i<a.length();i++)photos.add(cleanWebp(Base64.decode(a.getString(i),Base64.DEFAULT)));}
        catch(Exception e){toast("配图草稿不可用");}
        LinearLayout tools=box(true);body.addView(tools);
        tools.addView(button("复制 AI 模板",false,v->copyPrompt()));
        tools.addView(button("导入草稿",false,v->{
            EditText input=edit("粘贴 AI 返回的 JSON，替换当前文字，保留配图",5000);
            AlertDialog imp=new AlertDialog.Builder(ctx).setTitle("导入 AI 草稿").setView(input).setPositiveButton("替换文字",null).setNegativeButton("取消",null).show();
            imp.getButton(-1).setOnClickListener(w->{
                try{
                    JSONObject o=new JSONObject(input.getText().toString().trim());
                    int pos=java.util.Arrays.asList(TARGETS).indexOf(o.getString("target"));
                    String t=o.getString("title").trim(),b=o.getString("body").trim(),url=o.optString("pr","").trim();
                    if(pos<0||t.isEmpty()||t.length()>56||b.isEmpty()||(!url.isEmpty()&&!valid(url))||url.length()>240)throw new JSONException("字段无效");
                    if(!b.startsWith("【AI 整理】"))b="【AI 整理】"+b;
                    if(b.length()>1000)throw new JSONException("说明过长");
                    target.setSelection(pos);title.setText(t);desc.setText(b);pr.setText(url);imp.dismiss();
                }catch(JSONException e){toast("请核对模板中的 JSON、适用版本、字数和 PR 链接");}
            });
        }));
        LinearLayout strip=box(true);
        Button add=button("＋ 配图  ·  最多 3 张",false,v->{
            if(photos.size()>=3){toast("最多添加 3 张图");return;}
            picker=data->{
                ClipData selected=data.getClipData();int count=selected==null?1:selected.getItemCount();
                if(count+photos.size()>3){toast("合计最多 3 张，请重新选择");return;}
                v.setEnabled(false);((Button)v).setText("正在处理…");
                new Thread(()->{
                    ArrayList<String> batch=new ArrayList<>();
                    try{for(int i=0;i<count;i++)batch.add(encode(selected==null?data.getData():selected.getItemAt(i).getUri()));}
                    catch(Exception e){batch.clear();}
                    ctx.runOnUiThread(()->{
                        if(!v.isAttachedToWindow())return;
                        v.setEnabled(true);((Button)v).setText("＋ 配图  ·  最多 3 张");
                        if(batch.isEmpty()){toast("无法读取图片，请换一张");return;}
                        photos.addAll(batch);thumbs(strip,photos);
                    });
                }).start();
            };
            try{ctx.startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).setType("image/*").addCategory(Intent.CATEGORY_OPENABLE).putExtra(Intent.EXTRA_ALLOW_MULTIPLE,true),PICK);}
            catch(ActivityNotFoundException e){picker=null;toast("未找到图片选择器");}
        });
        body.addView(add);body.addView(strip);thumbs(strip,photos);
        body.addView(text("提交后社区成员可见。请遮挡图片里的身份信息、密钥和项目数据。",13,MUTED,false));
        ScrollView host=new ScrollView(ctx);host.addView(body);
        AlertDialog d=new AlertDialog.Builder(ctx).setTitle("提交功能提案").setView(host)
            .setPositiveButton("发布",null).setNeutralButton("存草稿",null).setNegativeButton("取消",null).show();
        Runnable save=()->drafts.edit().putString("photos",new JSONArray(photos).toString()).putString("title",title.getText().toString()).putString("body",desc.getText().toString())
            .putString("pr",pr.getText().toString()).putInt("target",target.getSelectedItemPosition()).apply();
        d.getButton(-3).setOnClickListener(v->{if(!add.isEnabled())return;save.run();d.dismiss();toast("草稿仅保存在本机");});
        d.getButton(-1).setOnClickListener(v->{
            String t=title.getText().toString().trim(),b=desc.getText().toString().trim(),u=pr.getText().toString().trim();
            if(t.isEmpty()||b.isEmpty()){toast("请填写功能名称和说明");return;}
            if(!u.isEmpty()&&!valid(u)){toast("请输入 GitHub PR 链接");return;}
            if(!add.isEnabled()||busy){toast("请等待处理完成");return;}
            save.run();if(!canWrite())return;
            int selection=target.getSelectedItemPosition();
            JSONArray images=new JSONArray(photos);
            new AlertDialog.Builder(ctx).setTitle("确认发布？").setMessage(t+"\n"+photos.size()+" 张图片 · 社区可见，请确认内容已脱敏").setNegativeButton("取消",null).setPositiveButton("确认发布",(dialog,which)->{
            if(busy)return;
            String nonce=UUID.nameUUIDFromBytes((t+"\n"+b+"\n"+u+"\n"+TARGETS[selection]+images.toString()).getBytes(java.nio.charset.StandardCharsets.UTF_8)).toString();
            newest=true;page=0;
            request(json("action","create","title",t,"body",b,"pr",u,"target",TARGETS[selection],"photos",images,"nonce",nonce),
                ()->{drafts.edit().clear().apply();d.dismiss();toast("已提交");});
            }).show();
        });
    }
    boolean valid(String s){return s.matches("https://github[.]com/[a-zA-Z0-9_-]+/[a-zA-Z0-9_.-]+/pull/[1-9][0-9]{0,11}")&&!s.contains("/..")&&!s.contains("/./");}
    void detail(JSONObject f){
        LinearLayout body=box(false);body.setPadding(dp(16),0,dp(16),0);
        body.addView(text(f.optString("body"),16,INK,false));
        if(!f.optString("note").isEmpty())body.addView(text("维护者 · "+f.optString("note"),14,PURPLE,true));
        body.addView(button("复制开发说明",false,v->{
            String brief="SciTaste #"+f.optInt("id")+" · "+f.optString("title")+"\n适用版本："+f.optString("target")+"\n"+f.optString("body")+"\n\n验证步骤：\n权限变化：\n兼容性：";
            ctx.getSystemService(ClipboardManager.class).setPrimaryClip(ClipData.newPlainText("SciTaste",brief));toast("已复制");
        }));
        JSONArray links=f.optJSONArray("prs");
        if(links!=null)for(int i=0;i<links.length();i++){
            JSONObject pr=links.optJSONObject(i);String url=pr.optString("url");
            if(valid(url))body.addView(button(pr.optString("author")+"  ·  "+url.substring(19),false,v->{
                try{ctx.startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(url)));}
                catch(ActivityNotFoundException e){toast("未找到浏览器");}
            }));
        }
        boolean open=!f.optString("status").equals("已合并");
        EditText link=edit("关联自己的 GitHub PR",240);if(open)body.addView(link);
        ScrollView host=new ScrollView(ctx);host.addView(body);
        AlertDialog.Builder builder=new AlertDialog.Builder(ctx).setTitle("#"+f.optInt("id")+" "+f.optString("title")).setView(host).setNegativeButton("关闭",null);
        if(open)builder.setPositiveButton("关联 PR",null);
        AlertDialog d=builder.show();
        if(open)d.getButton(-1).setOnClickListener(v->{
            String url=link.getText().toString().trim();
            if(!valid(url)){toast("请填写完整的 GitHub PR 链接");return;}
            if(canWrite())request(json("action","link","id",f.optInt("id"),"pr",url),()->{d.dismiss();toast("已关联，等待维护者审核");});
        });
    }
}
