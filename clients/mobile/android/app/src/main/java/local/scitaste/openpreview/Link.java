package local.scitaste.openpreview;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.security.cert.*;
import javax.net.ssl.*;
import android.security.keystore.*;
import android.content.Context;
import android.util.Base64;
import org.json.JSONObject;

final class Link {
    private final String[] endpoints;
    private final String pin, key;
    final boolean ticket;
    private volatile String active;
    Link(String code) {
        String[] f=code.trim().split("[|]",-1);
        if(f.length!=5||!f[0].matches("ST[123]")||
           !f[2].matches("[0-9]{1,5}")||
           Integer.parseInt(f[2])<1||Integer.parseInt(f[2])>65535||
           !f[3].matches("[0-9a-f]{64}")||!f[4].matches("[A-Za-z0-9_-]{32}"))
            throw new IllegalArgumentException();
        ticket=f[0].equals("ST2");pin=f[3];key=f[4];
        endpoints=f[1].split(",",-1);
        if(endpoints.length>6)throw new IllegalArgumentException();
        for(int i=0;i<endpoints.length;i++){
            String addr=endpoints[i];
            if(!addr.matches("[0-9a-fA-F.:]{2,45}")||!android.net.InetAddresses.isNumericAddress(addr))
                throw new IllegalArgumentException();
            InetAddress ip=android.net.InetAddresses.parseNumericAddress(addr);
            if(ip.isAnyLocalAddress()||ip.isLoopbackAddress()||ip.isMulticastAddress()||ip.isLinkLocalAddress())
                throw new IllegalArgumentException();
            endpoints[i]="https://"+(addr.contains(":")?"["+addr+"]":addr)+":"+f[2];
        }
        if(endpoints.length==1)active=endpoints[0];
    }
    String call(String path,JSONObject data)throws Exception{
        if(endpoints.length>1){
            java.util.concurrent.ExecutorService pool=java.util.concurrent.Executors.newFixedThreadPool(endpoints.length);
            java.util.List<java.util.concurrent.Callable<String>> attempts=new java.util.ArrayList<>();
            for(String endpoint:endpoints)attempts.add(()->{
                request(endpoint,"/probe",new JSONObject());
                return endpoint;
            });
            try{active=pool.invokeAny(attempts,5,java.util.concurrent.TimeUnit.SECONDS);}
            finally{pool.shutdownNow();}
        }
        // Only probes race. Never replay a message or a pairing exchange.
        return request(active,path,data);
    }
    private String request(String endpoint,String path,JSONObject data)throws Exception{
        boolean probe=path.equals("/probe");
        X509TrustManager trust=new X509TrustManager(){
            public X509Certificate[] getAcceptedIssuers(){return new X509Certificate[0];}
            public void checkClientTrusted(X509Certificate[] c,String a)throws CertificateException{throw new CertificateException();}
            public void checkServerTrusted(X509Certificate[] c,String a)throws CertificateException{
                if(c==null||c.length==0)throw new CertificateException();
                c[0].checkValidity();
                try{
                    byte[] hash=MessageDigest.getInstance("SHA-256").digest(c[0].getEncoded());
                    StringBuilder s=new StringBuilder();
                    for(byte b:hash)s.append(String.format(java.util.Locale.ROOT,"%02x",b&255));
                    if(!pin.equals(s.toString()))throw new CertificateException();
                }catch(NoSuchAlgorithmException e){throw new CertificateException(e);}
            }
        };
        SSLContext tls=SSLContext.getInstance("TLS");
        tls.init(null,new TrustManager[]{trust},null);
        HttpsURLConnection h=(HttpsURLConnection)new URL(endpoint+path).openConnection();
        h.setSSLSocketFactory(tls.getSocketFactory());
        h.setInstanceFollowRedirects(false);
        h.setConnectTimeout(probe?3000:7000);h.setReadTimeout(probe?1800:(path.equals("/ask")||path.equals("/shared")||path.equals("/desk"))?190000:10000);
        h.setRequestMethod("POST");
        if(!probe)h.setRequestProperty("Authorization","Bearer "+key);
        h.setRequestProperty("Content-Type","application/json");
        byte[] b=data.toString().getBytes(StandardCharsets.UTF_8);
        h.setDoOutput(true);h.setFixedLengthStreamingMode(b.length);
        try{
            try(OutputStream out=h.getOutputStream()){out.write(b);}
            int status=h.getResponseCode();
            if(status==401)throw new SecurityException();
            if(status==409&&path.equals("/desk")){try(java.io.BufferedReader reader=new java.io.BufferedReader(new java.io.InputStreamReader(h.getErrorStream(),"UTF-8"))){return reader.readLine();}}
            if(status!=200)throw new IOException();
            try(InputStream in=h.getInputStream();ByteArrayOutputStream bytes=new ByteArrayOutputStream()){
                byte[] buf=new byte[4096];int n;
                while((n=in.read(buf))!=-1){
                    if(bytes.size()+n>2097152)throw new IOException();
                    bytes.write(buf,0,n);
                }
                return bytes.toString("UTF-8");
            }
        }finally{h.disconnect();}
    }
    static String vault(Context ctx,String input)throws Exception{
        String alias="station";
        KeyStore store=KeyStore.getInstance("AndroidKeyStore");store.load(null);
        android.content.SharedPreferences prefs=ctx.getSharedPreferences("pair",0);
        if(input!=null&&input.isEmpty()){
            prefs.edit().clear().commit();store.deleteEntry(alias);return "";
        }
        if(input==null&&!prefs.contains(alias))return "";
        if(!store.containsAlias(alias)){
            javax.crypto.KeyGenerator gen=javax.crypto.KeyGenerator.getInstance("AES","AndroidKeyStore");
            gen.init(new KeyGenParameterSpec.Builder(alias,3).setBlockModes("GCM")
                .setEncryptionPaddings("NoPadding").build());
            gen.generateKey();
        }
        Key k=store.getKey(alias,null);
        javax.crypto.Cipher cipher=javax.crypto.Cipher.getInstance("AES/GCM/NoPadding");
        if(input==null){
            String[] fields=prefs.getString(alias,"").split(":");
            cipher.init(2,k,new javax.crypto.spec.GCMParameterSpec(128,Base64.decode(fields[0],2)));
            return new String(cipher.doFinal(Base64.decode(fields[1],2)),StandardCharsets.UTF_8);
        }
        cipher.init(1,k);
        String sealed=Base64.encodeToString(cipher.getIV(),2)+":"+
            Base64.encodeToString(cipher.doFinal(input.getBytes(StandardCharsets.UTF_8)),2);
        if(!prefs.edit().putString(alias,sealed).commit())throw new IOException();
        return "";
    }
}
