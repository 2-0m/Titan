package app.cste.student;

import org.json.JSONObject;
import org.json.JSONException;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;

/** Memory-only credentials. All calls are serialized by the account screen worker. */
final class AcademicClient {
    private String origin, access, refresh;

    static String validate(String input) throws IOException {
        try {
            URI u=new URI(input.trim());
            if (u.getHost()==null || u.getRawUserInfo()!=null || u.getQuery()!=null
                    || u.getFragment()!=null || !Arrays.asList("", "/").contains(u.getPath())
                    || u.getPort()>65535 || u.getPort()==0) throw new IOException();
            if (!"https".equals(u.getScheme()) && !(BuildConfig.DEBUG && "http".equals(u.getScheme())
                    && "127.0.0.1".equals(u.getHost()) && u.getPort()==8000)) throw new IOException();
            return u.getScheme()+"://"+u.getRawAuthority();
        } catch (URISyntaxException e) { throw new IOException(); }
    }

    void configure(String address) throws IOException {
        if (access!=null) throw new IOException();
        origin=validate(address);
    }
    void clear() { access=null; refresh=null; }
    boolean signedIn() { return access!=null; }

    static JSONObject data(Object... fields) {
        JSONObject result=new JSONObject();
        try {
            for (int i=0;i<fields.length;i+=2) result.put((String)fields[i],fields[i+1]);
        } catch (JSONException ex) { throw new IllegalArgumentException(ex); }
        return result;
    }

    static final class Fault extends IOException {
        final int status;
        Fault(int code,String detail) { super(detail); status=code; }
    }
    private void tokens(JSONObject object) throws JSONException {
        access=object.getString("access");
        refresh=object.getString("refresh");
    }
    JSONObject call(String path, Object body, String preview) throws Exception {
        try {
            JSONObject result=send(path,body,preview);
            if (path.equals("/login")) tokens(result);
            return result;
        } catch (Fault f) {
            if (f.status!=401 || refresh==null || !"expired".equals(f.getMessage())) throw f;
            try { tokens(send("/refresh",data("refresh",refresh),null)); }
            catch (Exception e) { clear(); throw e; }
            return send(path,body,preview);
        }
    }

    private JSONObject send(String path,Object body,String preview) throws Exception {
        HttpURLConnection c=(HttpURLConnection)new URL(origin+path).openConnection();
        c.setConnectTimeout(8000);
        c.setReadTimeout(12000);
        c.setInstanceFollowRedirects(false);
        c.setUseCaches(false);
        try {
            if (access!=null) c.setRequestProperty("Authorization","Bearer "+access);
            if (preview!=null) c.setRequestProperty("X-Preview",preview);
            if (body!=null) {
                c.setRequestMethod("POST");
                c.setDoOutput(true);
                boolean binary=body instanceof byte[];
                byte[] raw=binary?(byte[])body:body.toString().getBytes(StandardCharsets.UTF_8);
                c.setRequestProperty("Content-Type",binary?"application/octet-stream":"application/json");
                c.setFixedLengthStreamingMode(raw.length);
                try(OutputStream out=c.getOutputStream()) { out.write(raw); }
            }
            int status=c.getResponseCode();
            if(status>=300 && status<400) throw new IOException();
            try(InputStream in=status>=400?c.getErrorStream():c.getInputStream()){
                if(in==null) throw new IOException();
                JSONObject result=new JSONObject(new String(read(in,2097152),StandardCharsets.UTF_8));
                if(status!=200) throw new Fault(status,result.optString("detail"));
                return result;
            }
        } finally { c.disconnect(); }
    }

    static byte[] read(InputStream in,int limit) throws IOException {
        ByteArrayOutputStream out=new ByteArrayOutputStream();
        byte[] buffer=new byte[8192];
        int n;
        while ((n=in.read(buffer))!=-1) {
            if(out.size()+n>limit) throw new IOException();
            out.write(buffer,0,n);
        }
        return out.toByteArray();
    }
}