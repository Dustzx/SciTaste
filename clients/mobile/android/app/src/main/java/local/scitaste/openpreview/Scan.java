package local.scitaste.openpreview;

import android.app.Activity;
import android.content.Intent;
import android.graphics.*;
import android.hardware.Camera;
import android.os.Bundle;
import android.view.*;
import android.widget.*;
import com.google.zxing.*;
import com.google.zxing.common.HybridBinarizer;
import com.google.zxing.qrcode.QRCodeReader;
import java.util.concurrent.Executors;
import java.util.concurrent.ExecutorService;

@SuppressWarnings("deprecation")
public final class Scan extends Activity implements SurfaceHolder.Callback {
    private SurfaceHolder holder;
    private Camera camera;
    private final ExecutorService reader=Executors.newSingleThreadExecutor();
    private boolean visible,ready;
    private TextView hint;

    static String read(LuminanceSource source){
        try{
            Result qr=new QRCodeReader().decode(new BinaryBitmap(new HybridBinarizer(source)));
            String s=qr.getText();
            if(s!=null&&s.startsWith("ST2|")&&new Link(s).ticket)return s;
        }catch(ReaderException|IllegalArgumentException ignored){}
        return null;
    }
    static String image(android.content.ContentResolver resolver,android.net.Uri uri)throws Exception{
        ImageDecoder.Source src=ImageDecoder.createSource(resolver,uri);
        Bitmap b=ImageDecoder.decodeBitmap(src,(d,info,s)->{
            d.setAllocator(ImageDecoder.ALLOCATOR_SOFTWARE);
            android.util.Size size=info.getSize();
            d.setTargetSampleSize(Math.max(1,(Math.max(size.getWidth(),size.getHeight())+1999)/2000));
        });
        int w=b.getWidth(),h=b.getHeight();
        int[] pixels=new int[w*h];b.getPixels(pixels,0,w,0,0,w,h);b.recycle();
        return read(new RGBLuminanceSource(w,h,pixels));
    }
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(Connect.INK);root.setGravity(Gravity.CENTER);
        root.setOnApplyWindowInsetsListener((v,i)->{
            Insets bars=i.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());
            v.setPadding(bars.left,bars.top,bars.right,bars.bottom);return i;
        });
        hint=new TextView(this);hint.setText("请对准自己电脑上的二维码");hint.setTextColor(Color.WHITE);
        hint.setTextSize(18);hint.setGravity(Gravity.CENTER);hint.setPadding(20,44,20,44);root.addView(hint);
        FrameLayout area=new FrameLayout(this);root.addView(area,new LinearLayout.LayoutParams(-1,0,1));
        SurfaceView preview=new SurfaceView(this);area.addView(preview);
        holder=preview.getHolder();holder.addCallback(this);
        Button cancel=new Button(this);cancel.setText("取消");cancel.setOnClickListener(v->finish());
        root.addView(cancel);setContentView(root);
    }
    @Override public void surfaceCreated(SurfaceHolder h){ready=true;start();}
    @Override public void surfaceChanged(SurfaceHolder h,int fmt,int w,int height){}
    @Override public void surfaceDestroyed(SurfaceHolder h){ready=false;stop();}
    @Override protected void onResume(){super.onResume();visible=true;start();}
    @Override protected void onPause(){visible=false;stop();super.onPause();}
    @Override protected void onDestroy(){reader.shutdownNow();super.onDestroy();}
    private void stop(){
        if(camera!=null){camera.setPreviewCallback(null);camera.release();camera=null;}
    }
    private void start(){
        if(!visible||!ready||camera!=null)return;
        try{
            camera=Camera.open();
            Camera.Parameters params=camera.getParameters();
            if(params.getSupportedFocusModes().contains(Camera.Parameters.FOCUS_MODE_CONTINUOUS_PICTURE))
                params.setFocusMode(Camera.Parameters.FOCUS_MODE_CONTINUOUS_PICTURE);
            params.setPreviewFormat(ImageFormat.NV21);
            camera.setParameters(params);camera.setDisplayOrientation(90);
            camera.setPreviewDisplay(holder);camera.startPreview();
            camera.setOneShotPreviewCallback(this::frame);
        }catch(Exception e){stop();hint.setText("无法使用相机，请返回后从相册识别");}
    }
    private void frame(byte[] bytes,Camera source){
        if(camera!=source||!visible)return;
        Camera.Size size=source.getParameters().getPreviewSize();
        reader.execute(()->{
            int w=size.width,h=size.height;
            String code=bytes==null?null:read(new PlanarYUVLuminanceSource(bytes,w,h,0,0,w,h,false));
            runOnUiThread(()->{
                if(camera!=source||!visible)return;
                if(code!=null){
                    setResult(RESULT_OK,new Intent().putExtra("code",code));finish();
                }else hint.postDelayed(()->{
                    if(camera==source&&visible)source.setOneShotPreviewCallback(this::frame);
                },130);
            });
        });
    }
}
