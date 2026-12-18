package app.cste.student;

import android.app.*;
import android.content.*;
import android.content.res.Configuration;
import android.graphics.*;
import android.graphics.drawable.GradientDrawable;
import android.os.*;
import android.text.InputType;
import android.view.*;
import android.widget.*;
import org.json.*;
import java.io.*;
import java.net.URLEncoder;
import java.util.*;
import java.util.concurrent.*;
import static app.cste.student.AcademicClient.data;

public final class Portal extends Activity {
    private final AcademicClient api=new AcademicClient();
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private final Deque<Runnable> history=new ArrayDeque<>();
    private LinearLayout body;
    private boolean ar,dark,busy;
    private int ink,paper,accent,background;
    private SharedPreferences prefs;
    private JSONObject me,board;
    private int offset,filter;
    private String query="";
    private interface Result { void show(JSONObject result); }
    private interface Job { JSONObject run() throws Exception; }
    private String t(String a,String b) {return ar?a:b;}
    private int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
    private String value(EditText field){return field.getText().toString();}
    private boolean global(){return me.optBoolean("global_admin");}
    private boolean can(String permission){
        JSONArray list=me.optJSONArray("permissions");
        for(int i=0;i<list.length();i++) if(permission.equals(list.optString(i)))return true;
        return false;
    }
    @Override protected void onCreate(Bundle state){
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        prefs=getSharedPreferences("local",MODE_PRIVATE);
        ar=prefs.getBoolean("ar",true);
        dark=prefs.getBoolean("dark",(getResources().getConfiguration().uiMode
                & Configuration.UI_MODE_NIGHT_MASK)==Configuration.UI_MODE_NIGHT_YES);
        setTheme(dark?android.R.style.Theme_Material_NoActionBar:android.R.style.Theme_Material_Light_NoActionBar);
        ink=dark?0xffeef7f3:0xff153d39;
        accent=dark?0xffd4fa99:0xff104b44;
        paper=dark?0xff1b2d2c:Color.WHITE;
        background=dark?0xff101c1c:0xfff4f7f5;
        getWindow().setStatusBarColor(0xff104b44);
        login();
    }
    private GradientDrawable shape(int color){
        GradientDrawable d=new GradientDrawable();
        d.setCornerRadius(dp(16));
        d.setColor(color);
        return d;
    }
    private void page(String title){
        ScrollView root=new ScrollView(this);
        root.setBackgroundColor(background);
        root.setLayoutDirection(ar?View.LAYOUT_DIRECTION_RTL:View.LAYOUT_DIRECTION_LTR);
        body=new LinearLayout(this);
        body.setOrientation(LinearLayout.VERTICAL);
        int edge=Math.max(dp(18),(getResources().getDisplayMetrics().widthPixels-dp(620))/2);
        body.setPadding(edge,dp(18),edge,dp(36));
        root.addView(body);
        setContentView(root);
        TextView brand=text("CSTE Student",16);
        brand.setTextColor(accent);
        text(title,26);
    }
    private <T extends View> T add(T v){
        LinearLayout.LayoutParams params=new LinearLayout.LayoutParams(-1,-2);
        params.topMargin=dp(10);
        body.addView(v,params);
        return v;
    }
    private TextView text(String s,int size){
        TextView v=new TextView(this);
        v.setText(s);
        v.setTextColor(ink);
        v.setTextSize(size);
        if(size>=18)v.setTypeface(Typeface.DEFAULT_BOLD);
        return add(v);
    }
    private Button btn(String title,Runnable action){
        Button b=new Button(this);
        b.setText(title);
        b.setAllCaps(false);
        b.setTextColor(ink);
        b.setBackground(shape(paper));
        b.setMinimumHeight(dp(50));
        b.setPadding(dp(14),dp(10),dp(14),dp(10));
        b.setOnClickListener(v->{if(!busy)action.run();});
        return add(b);
    }
    private void primary(String title,Runnable action){
        Button b=btn(title,action);
        b.setTextColor(0xff104b44);
        b.setBackground(shape(0xffd4fa99));
    }
    private EditText input(String hint,boolean secret){
        EditText e=new EditText(this);
        e.setHint(hint);
        e.setContentDescription(hint);
        e.setSingleLine();
        e.setSaveEnabled(false);
        e.setInputType(InputType.TYPE_CLASS_TEXT|(secret?InputType.TYPE_TEXT_VARIATION_PASSWORD:
                InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS));
        e.setTextColor(ink);
        e.setHintTextColor(dark?0xffb5c9c4:0xff536966);
        e.setBackground(shape(paper));
        e.setPadding(dp(16),dp(14),dp(16),dp(14));
        if(Build.VERSION.SDK_INT>=26)e.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);
        return add(e);
    }
    private void go(Runnable back,Runnable next){history.push(back);next.run();}
    private void backButton(){btn(t("رجوع","Back"),this::onBackPressed);}
    @Override public void onBackPressed(){
        if(busy)return;
        if(!history.isEmpty()){history.pop().run();return;}
        if(api.signedIn()){logout();return;}
        finish();
    }
    @Override protected void onDestroy(){
        worker.shutdownNow();
        super.onDestroy();
    }
    private void toast(String msg){Toast.makeText(this,msg,Toast.LENGTH_LONG).show();}
    private void ask(String title,Runnable action){
        new AlertDialog.Builder(this).setMessage(title).setNegativeButton(t("إلغاء","Cancel"),null)
                .setPositiveButton(t("تأكيد","Confirm"),(d,i)->action.run()).show();
    }
    private void run(Job task,Result then){
        if(busy)return;
        busy=true;
        ProgressBar progress=new ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);
        progress.setIndeterminate(true);
        body.addView(progress,0);
        worker.execute(()->{
            JSONObject result=null;
            Exception failure=null;
            try {result=task.run();}catch(Exception e){failure=e;}
            JSONObject reply=result;
            Exception error=failure;
            runOnUiThread(()->{
                if(isDestroyed()||isFinishing())return;
                busy=false;
                body.removeView(progress);
                if(error==null){then.show(reply);return;}
                if(!api.signedIn()&&me!=null){me=null;board=null;history.clear();login();}
                if(error instanceof AcademicClient.Fault){
                    int status=((AcademicClient.Fault)error).status;
                    if(status==403){history.clear(); if(me!=null)profile();}
                    toast(status==429?t("محاولات كثيرة. انتظر دقيقة.","Too many attempts. Wait a minute."):
                          status==403?t("ليست لديك صلاحية","Permission denied"):
                          status==401?t("تحقق من بيانات الدخول أو الجلسة","Check credentials or session"):
                          status==409?t("تعارض أو تكرار. حدّث البيانات.","Conflict or duplicate. Refresh data."):
                          t("تحقق من الحقول والرمز","Check the fields and code"));
                }else toast(t("تعذر الاتصال أو قراءة البيانات. تحقق من العنوان.","Cannot connect or read data. Check the address."));
            });
        });
    }
    private void request(String path,JSONObject payload,Result then){
        run(()->api.call(path,payload,null),then);
    }

    private void login(){
        page(t("حساب القسم","Department account"));
        text(t("استخدم عنوان الخادم الموثوق من إدارة القسم فقط. لا يوجد خادم افتراضي.",
               "Use only a trusted department server. No server is preconfigured."),15);
        EditText url=input(t("عنوان الخادم HTTPS","HTTPS server URL"),false);
        url.setText(prefs.getString("server",""));
        EditText user=input(t("معرّف الحساب","Account ID"),false);
        EditText pass=input(t("كلمة المرور","Password"),true);
        primary(t("دخول","Log in"),()->{
            if(!address(url))return;
            JSONObject payload=data("login",value(user).trim(),"password",value(pass));
            pass.setText("");
            request("/login",payload,j->{
                prefs.edit().putString("server",value(url).trim()).apply();
                history.clear();
                loadProfile();
            });
        });
        btn(t("تفعيل دعوة أو استعادة الحساب","Redeem invitation or recovery code"),()->{
            if(address(url))go(this::login,()->change(true));
        });
        backButton();
    }
    private boolean address(EditText url){
        try {api.configure(value(url));return true;}
        catch(IOException ex){url.setError(t("مطلوب عنوان HTTPS موثوق","Trusted HTTPS origin required"));return false;}
    }
    private void change(boolean code){
        page(code?t("تفعيل أو استعادة","Activate or recover"):t("تغيير كلمة المرور","Change password"));
        if(code)text(t("احصل على رمز لمرة واحدة من الإدارة بعد التحقق من هويتك.","Request a one-time code from an administrator after identity verification."),15);
        EditText current=input(code?t("الرمز","Code"):t("كلمة المرور الحالية","Current password"),true);
        EditText next=input(t("كلمة مرور جديدة، 12 حرفاً على الأقل","New password, at least 12 characters"),true);
        EditText repeat=input(t("تأكيد كلمة المرور","Repeat password"),true);
        primary(t("حفظ","Save"),()->{
            if(!value(next).equals(value(repeat))||value(next).length()<12){
                repeat.setError(t("تحقق من التطابق والطول","Check length and match"));return;
            }
            request(code?"/redeem":"/password",data(code?"code":"current",value(current),"password",value(next)),r->{
                toast(t("تم الحفظ. سجل الدخول مجدداً.","Saved. Sign in again."));
                clear();
            });
        });
        backButton();
    }
    private void clear(){
        api.clear();history.clear();me=null;board=null;query="";filter=offset=0;
        login();
    }
    private void logout(){
        request("/logout",data(),j->clear());
    }
    private void loadProfile(){
        request("/me",null,r->{me=r;profile();});
    }
    private void profile(){
        history.clear();
        page(me.optString("name"));
        text(me.optString("login")+"  ·  "+me.optJSONArray("roles").toString(),16);
        if(me.optBoolean("representative"))text(t("ممثل مكلّف","Appointed representative"),16);
        if(me.optBoolean("admin"))primary(t("لوحة الإدارة","Administration"),this::dashboard);
        btn(t("جلساتي","My sessions"),()->request("/sessions",null,r->
                go(this::profile,()->sessions(r.optJSONArray("sessions"),r.optInt("current")))));
        btn(t("تغيير كلمة المرور","Change password"),()->go(this::profile,()->change(false)));
        btn(t("تسجيل الخروج","Sign out"),this::logout);
        btn(t("خروج محلي عند انقطاع الاتصال","Leave locally if offline"),()->ask(
                t("تبقى الجلسة بالخادم حتى الإلغاء أو انتهاء المدة.","Server session remains valid until expiry or revocation."),this::clear));
    }
    private void sessions(JSONArray rows,int current){
        page(t("الجلسات","Sessions"));
        for(int i=0;i<rows.length();i++){
            JSONObject row=rows.optJSONObject(i);
            int sid=row.optInt("id");
            String label="#"+sid+" · "+new Date(row.optLong("created")*1000);
            if(sid==current)text(label+" · "+t("الحالية","Current"),15);
            else btn(t("إلغاء ","Revoke ")+label,()->ask(label,()->
                    request("/sessions/"+sid+"/revoke",data(),r->{if(current>0)profile();else dashboard();})));
        }
        backButton();
    }

    private JSONArray list(String key){return board.optJSONArray(key);}
    private String label(String key,int id){
        if(id==0)return t("الكل","All");
        JSONArray rows=list(key);
        for(int i=0;i<rows.length();i++){
            JSONObject row=rows.optJSONObject(i);
            if(row.optInt("id")==id){
                String name=row.optString("name");
                if(key.equals("units") && row.optInt("parent")!=0)
                    return label(key,row.optInt("parent"))+" / "+name;
                return name;
            }
        }
        return "#"+id;
    }
    private final class Choice {
        final Spinner menu;
        final List<Integer> ids=new ArrayList<>();
        Choice(String key,String kind,String title){
            text(title,15);
            menu=new Spinner(Portal.this);
            ids.add(0);
            List<String> names=new ArrayList<>();
            names.add("—");
            JSONArray rows=list(key);
            for(int i=0;i<rows.length();i++){
                JSONObject item=rows.optJSONObject(i);
                if(kind!=null&&!item.optString("kind").equals(kind))continue;
                int id=item.optInt("id");
                ids.add(id);
                names.add("#"+id+" · "+label(key,id));
            }
            ArrayAdapter<String> adapter=new ArrayAdapter<>(Portal.this,android.R.layout.simple_spinner_item,names);
            adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
            menu.setAdapter(adapter);
            menu.setMinimumHeight(dp(48));
            menu.setContentDescription(title);
            add(menu);
        }
        int id(){return ids.get(menu.getSelectedItemPosition());}
        Integer nullable(){return id()==0?null:id();}
    }
    private Choice scope(){return new Choice("units",null,t("النطاق الدراسي","Academic scope"));}
    private void dashboard(){
        String path="/admin?offset="+offset+(filter==0?"":"&unit="+filter);
        try{path+="&q="+URLEncoder.encode(query,"UTF-8");}catch(UnsupportedEncodingException e){return;}
        request(path,null,r->{board=r;me=r.optJSONObject("me");history.clear();go(this::profile,this::panel);});
    }
    private void panel(){
        page(t("لوحة الإدارة","Administration"));
        if(can("read")){
            text(t("الطلبة المطابقون · ","Matching students · ")+board.optInt("total")+
                    t("     النشطون · ","     Active · ")+board.optInt("active"),18);
            primary(t("الطلبة والبحث","Students and search"),()->go(this::panel,this::people));
        }
        if(can("accounts"))btn(t("إضافة طالب","Add student"),()->go(this::panel,this::student));
        if(can("units")||can("subjects"))btn(t("الهيكل والمواد","Structure and subjects"),()->go(this::panel,this::structure));
        if(global())btn(t("الأدوار والصلاحيات","Roles and permissions"),()->go(this::panel,this::roles));
        if(can("audit"))btn(t("سجل النشاطات","Audit log"),()->go(this::panel,this::events));
        if(can("import")&&can("accounts"))btn(t("استيراد Excel","Import Excel"),()->go(this::panel,this::imports));
        btn(t("تحديث","Refresh"),this::dashboard);
        backButton();
    }
    private void people(){
        page(t("الطلبة","Students"));
        EditText search=input(t("الاسم أو المعرّف","Name or account ID"),false);
        search.setText(query);
        Choice unit=scope();
        unit.menu.setSelection(Math.max(0,unit.ids.indexOf(filter)));
        primary(t("بحث","Search"),()->{
            query=value(search).trim();filter=unit.id();offset=0;
            results();
        });
        text(t("النتائج · ","Results · ")+board.optInt("total"),16);
        JSONArray users=list("students");
        for(int i=0;i<users.length();i++){
            JSONObject user=users.optJSONObject(i);
            btn(user.optString("name")+" · "+user.optString("login")+"\n"+label("units",user.optInt("unit"))+
                    (user.optBoolean("active")?"":t(" · غير نشط"," · Inactive")),
                    ()->go(this::people,()->person(user)));
        }
        if(offset>0)btn(t("السابق","Previous"),()->{offset-=50;results();});
        if(offset+50<board.optInt("total"))btn(t("التالي","Next"),()->{offset+=50;results();});
        backButton();
    }
    private void results(){
        try{
            String path="/admin?offset="+offset+(filter==0?"":"&unit="+filter)+"&q="+URLEncoder.encode(query,"UTF-8");
            request(path,null,r->{board=r;people();});
        }catch(UnsupportedEncodingException e){throw new IllegalStateException(e);}
    }
    private void done(JSONObject r){
        if(r.has("code")){
            page(t("رمز لمرة واحدة","One-time code"));
            text(t("تحقق من الهوية وسلّم الرمز بقناة خاصة. لا يُعرض مجدداً.","Verify identity and deliver privately. The code is shown only once."),16);
            text(r.optString("code"),18).setTextIsSelectable(true);
            primary(t("تم","Done"),this::dashboard);
        }else dashboard();
    }
    private void student(){
        page(t("إنشاء حساب بدعوة","Create invited account"));
        EditText id=input(t("معرّف بحروف إنجليزية صغيرة وأرقام","Lowercase account ID"),false);
        EditText name=input(t("الاسم","Name"),false);
        Choice unit=scope();
        primary(t("إصدار دعوة","Issue invitation"),()->request("/admin/students",
                data("name",value(name),"login",value(id).trim(),"unit",unit.id()),this::done));
        backButton();
    }
    private void action(int user,String command,Integer scope,Integer role,Integer grant){
        ask(t("تأكيد العملية على الحساب ","Confirm action on account ")+"#"+user+" · "+command,
                ()->request("/admin/actions",data("user",user,"action",command,"scope",scope,
                        "role",role,"grant",grant),this::done));
    }
    private void person(JSONObject user){
        int id=user.optInt("id");
        page(user.optString("name"));
        text("#"+id+" · "+user.optString("login")+"\n"+label("units",user.optInt("unit")),16);
        if(user.optInt("representative")!=0)text(t("ممثل · ","Representative · ")+label("units",user.optInt("representative")),16);
        if(id==me.optInt("id")){backButton();return;}
        boolean active=user.optBoolean("active");
        if(can("accounts")){
            if(!user.optBoolean("enrolled"))btn(t("تجديد الدعوة","Renew invite"),()->action(id,"invite",null,null,null));
            else {
                btn(active?t("إيقاف الحساب","Suspend"):t("تفعيل الحساب","Activate"),
                        ()->action(id,active?"suspend":"activate",null,null,null));
                if(active)btn(t("إصدار رمز استعادة","Issue recovery code"),()->action(id,"reset",null,null,null));
            }
        }
        if(can("sessions")){
            JSONArray rows=new JSONArray();
            for(int i=0;i<list("sessions").length();i++){
                JSONObject session=list("sessions").optJSONObject(i);
                if(session.optInt("user_id")==id)rows.put(session);
            }
            btn(t("جلسات الحساب · ","Sessions · ")+rows.length(),
                    ()->go(()->person(user),()->sessions(rows,-1)));
            btn(t("إلغاء جميع الجلسات","Revoke all sessions"),()->action(id,"revoke_all",null,null,null));
        }
        Choice unit=scope();
        if(can("move"))btn(t("نقل إلى النطاق المحدد","Transfer to selection"),()->action(id,"transfer",unit.nullable(),null,null));
        if(can("appoint")){
            if(user.optInt("representative")==0)btn(t("تعيين ممثل","Appoint representative"),()->action(id,"appoint",unit.nullable(),null,null));
            else btn(t("عزل الممثل","Dismiss representative"),()->action(id,"dismiss",null,null,null));
        }
        if(global()){
            Choice role=new Choice("roles",null,t("الدور الجديد · Super Admin بلا نطاق","New role · no scope for Super Admin"));
            if(active)primary(t("منح الدور","Grant role"),()->action(id,"grant",unit.nullable(),role.nullable(),null));
            JSONArray grants=user.optJSONArray("grants");
            for(int i=0;i<grants.length();i++){
                JSONObject g=grants.optJSONObject(i);
                text(label("roles",g.optInt("role"))+" · "+label("units",g.optInt("scope")),17);
                btn(t("تبديل الدور بالمحدد","Replace with selection"),()->action(id,"replace",unit.nullable(),role.nullable(),g.optInt("id")));
                btn(t("سحب الدور","Revoke role"),()->action(id,"revoke",null,null,g.optInt("id")));
            }
        }
        backButton();
    }
    private void roles(){
        page(t("الأدوار والصلاحيات","Roles and permissions"));
        EditText name=input(t("اسم الدور المخصص","Custom role name"),false);
        Map<String,CheckBox> rights=new LinkedHashMap<>();
        String[] labels={"عرض الطلبة","الحسابات","النقل","الممثلون","الجلسات","السجل","الهيكل","الاستيراد","المواد"};
        int i=0;
        for(String key:new String[]{"read","accounts","move","appoint","sessions","audit","units","import","subjects"}){
            CheckBox c=add(new CheckBox(this));
            c.setText(t(labels[i++],key));
            c.setTextColor(ink);
            c.setMinHeight(dp(48));
            rights.put(key,c);
        }
        primary(t("حفظ الدور","Create role"),()->{
            JSONArray selected=new JSONArray();
            for(String k:rights.keySet())if(rights.get(k).isChecked())selected.put(k);
            request("/admin/roles",data("name",value(name),"permissions",selected),this::done);
        });
        for(int k=0;k<list("roles").length();k++){
            JSONObject r=list("roles").optJSONObject(k);
            text(r.optString("name")+" · "+r.optString("permissions"),15);
        }
        backButton();
    }
    private void events(){
        page(t("آخر العمليات","Recent operations"));
        JSONArray rows=list("events");
        for(int i=0;i<rows.length();i++){
            JSONObject e=rows.optJSONObject(i);
            text("#"+e.optInt("id")+" · "+e.optString("action")+"\n"+
                    e.optInt("actor")+" → "+e.optInt("target")+" · "+new Date(e.optLong("created")*1000),15);
        }
        backButton();
    }

    private void structure(){
        page(t("الهيكل الأكاديمي","Academic structure"));
        String[] kinds={"stage","shift","section","group","year","term","subject"};
        String[] names={"مرحلة","نوع الدراسة","شعبة","كروب","سنة دراسية","كورس","مادة"};
        for(int i=0;i<kinds.length;i++){
            String kind=kinds[i], title=t(names[i],kind);
            if((i==0||i==4||i==5)&&!global())continue;
            if(i<4&&!can("units") || i==6&&!can("subjects"))continue;
            btn(title,()->go(this::structure,()->editNode(kind,title)));
        }
        backButton();
    }
    private void editNode(String kind,String title){
        page(title);
        String table=kind.equals("year")?"years":kind.equals("term")?"terms":kind.equals("subject")?"subjects":"units";
        String parentKind=kind.equals("shift")?"stage":kind.equals("section")?"shift":kind.equals("group")?"section":null;
        Choice existing=new Choice(table,table.equals("units")?kind:null,t("للتعديل اختر عنصراً، وللإضافة اتركه فارغاً","Select to rename or leave blank to create"));
        Choice parent=kind.equals("stage")||kind.equals("year")?null:
                new Choice(kind.equals("term")?"years":"units",parentKind,t("يتبع إلى","Parent"));
        Choice term=kind.equals("subject")?new Choice("terms",null,t("الكورس","Term")):null;
        EditText name=input(t("الاسم الجديد","New name"),false);
        primary(t("حفظ","Save"),()->request("/admin/structure",data("kind",kind,"id",existing.nullable(),
                "name",value(name),"parent",parent==null?null:parent.nullable(),
                "term",term==null?null:term.nullable()),this::done));
        backButton();
    }
    private void imports(){
        page(t("استيراد قائمة طلاب","Import roster"));
        text(t("ملف إداري فقط، ورقة واحدة حتى 200 صف و1 MiB. الأعمدة بالترتيب:",
               "Administrative workbook only, one sheet, 200 rows and 1 MiB maximum. Columns:"),16);
        text("login   |   name   |   unit",17);
        text(t("استخدم رقم النطاق. سيُرسل ملف القائمة للخادم للمعاينة. لا تختر ملازم أو ملفات شخصية.",
               "Use the scope ID. The roster is sent for preview. Never select private study files."),16);
        primary(t("اختيار قائمة XLSX","Select XLSX roster"),()->{
            Intent pick=new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                    .putExtra(Intent.EXTRA_LOCAL_ONLY,true)
                    .setType("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet");
            try{startActivityForResult(pick,8);}catch(ActivityNotFoundException e){toast(t("تعذر فتح الملفات","Picker unavailable"));}
        });
        backButton();
    }
    @Override protected void onActivityResult(int code,int result,Intent intent){
        super.onActivityResult(code,result,intent);
        if(code!=8||result!=RESULT_OK||intent==null||intent.getData()==null
                ||!"content".equals(intent.getData().getScheme())||board==null||!can("import"))return;
        ask(t("إرسال ملف القائمة المحدد لمعاينة الاستيراد؟","Send this roster for preview?"),()->{
            byte[][] file=new byte[1][];
            run(()->{
                try(InputStream in=getContentResolver().openInputStream(intent.getData())){
                    byte[] bytes=AcademicClient.read(in,1048576);
                    if(bytes.length<4||bytes[0]!=80||bytes[1]!=75||bytes[2]!=3||bytes[3]!=4)throw new IOException();
                    file[0]=bytes;
                    return api.call("/admin/import/preview",bytes,null);
                }
            },reply->{
                page(t("معاينة","Preview"));
                JSONArray rows=reply.optJSONArray("rows");
                text(t("التكرار · ","Duplicates · ")+reply.optInt("duplicates"),18);
                for(int i=0;i<rows.length();i++){
                    JSONObject item=rows.optJSONObject(i);
                    text((item.optBoolean("duplicate")?"⚠ ":"")+item.optString("login")+" · "+
                         item.optString("name")+" · "+label("units",item.optInt("unit")),15);
                }
                if(reply.optInt("duplicates")==0)primary(t("اعتماد الاستيراد","Confirm import"),()->
                        run(()->api.call("/admin/import/confirm",file[0],reply.getString("preview")),this::done));
                backButton();
            });
        });
    }
}
