package app.cste.student;

import android.app.*;
import android.content.*;
import android.content.res.*;
import android.graphics.*;
import android.graphics.drawable.*;
import android.net.Uri;
import android.os.*;
import android.text.InputFilter;
import android.view.*;
import android.widget.*;
import java.util.Calendar;
import java.util.Locale;
import java.text.SimpleDateFormat;

import static app.cste.student.Study.*;

public final class StudentActivity extends Activity {
    private static final int[] TITLES = {R.string.home,R.string.library,R.string.plan,
            R.string.prep,R.string.news,R.string.assistant,R.string.account};
    private static final int[] ICONS = {R.drawable.ic_home,R.drawable.ic_library,
            R.drawable.ic_plan,R.drawable.ic_prep,R.drawable.ic_news,R.drawable.ic_assistant,
            R.drawable.ic_account};
    private static final int[] TABS = {HOME,PLAN,PREP,LIBRARY,ACCOUNT};
    private static final int LIME=0xffd4fa99, FOREST=0xff104b44;
    private SharedPreferences prefs;
    private Tasks tasks;
    private int page, bg, paper, ink, muted, accent, tint;
    private boolean dark, arabic;
    private LinearLayout body;
    private Reader reader;
    private Locale locale;
    private int dp(int n) { return Math.round(n * getResources().getDisplayMetrics().density); }

    @Override protected void attachBaseContext(Context base) {
        SharedPreferences p=base.getSharedPreferences("local", MODE_PRIVATE);
        Configuration c=new Configuration(base.getResources().getConfiguration());
        c.setLocale(p.getBoolean("ar",true) ? new Locale("ar","IQ") : Locale.ENGLISH);
        super.attachBaseContext(base.createConfigurationContext(c));
    }

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        prefs=getSharedPreferences("local", MODE_PRIVATE);
        tasks=new Tasks(prefs);
        arabic=prefs.getBoolean("ar",true);
        locale=arabic ? new Locale("ar","IQ") : Locale.ENGLISH;
        dark=prefs.getBoolean("dark",(getResources().getConfiguration().uiMode
                & Configuration.UI_MODE_NIGHT_MASK)==Configuration.UI_MODE_NIGHT_YES);
        setTheme(dark ? android.R.style.Theme_Material_NoActionBar :
                android.R.style.Theme_Material_Light_NoActionBar);
        bg=dark?0xff101c1c:0xfff4f7f5;
        paper=dark?0xff1b2d2c:Color.WHITE;
        ink=dark?0xfff2faf6:0xff122d2b;
        muted=dark?0xffaec4c0:0xff526966;
        accent=dark?LIME:FOREST;
        tint=dark?0xff29463e:0xffdff1e8;
        getWindow().setStatusBarColor(bg);
        getWindow().setNavigationBarColor(paper);
        int flags=dark?0:View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
        if (!dark && Build.VERSION.SDK_INT>=26) flags|=View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
        if (!dark && Build.VERSION.SDK_INT<26) getWindow().setNavigationBarColor(FOREST);
        getWindow().getDecorView().setSystemUiVisibility(flags);
        int start=prefs.getBoolean("guest",false)?HOME:INTRO;
        render(state==null?start:state.getInt("page",start));
    }

    @Override protected void onSaveInstanceState(Bundle state) {
        state.putInt("page",page);
        super.onSaveInstanceState(state);
    }
    @Override public void onBackPressed() {
        if (back(page)==page) super.onBackPressed(); else render(back(page));
    }
    @Override protected void onDestroy() {
        if (reader!=null) reader.close();
        super.onDestroy();
    }

    private GradientDrawable shape(int color,int r) {
        GradientDrawable d=new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(dp(r));
        return d;
    }
    private LinearLayout box(boolean horizontal) {
        LinearLayout b=new LinearLayout(this);
        b.setOrientation(horizontal?LinearLayout.HORIZONTAL:LinearLayout.VERTICAL);
        b.setGravity(horizontal?Gravity.CENTER_VERTICAL:Gravity.TOP);
        return b;
    }
    private void pad(View v,int x,int y) { v.setPadding(dp(x),dp(y),dp(x),dp(y)); }
    private void add(LinearLayout parent,View child,int gap) {
        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,-2);
        p.topMargin=dp(gap);
        parent.addView(child,p);
    }
    private void flex(LinearLayout parent,View child) {
        parent.addView(child,new LinearLayout.LayoutParams(0,-2,1));
    }
    private TextView label(CharSequence s,int size,int color,boolean bold) {
        TextView t=new TextView(this);
        t.setText(s);
        t.setTextColor(color);
        t.setTextSize(size);
        t.setTypeface(Typeface.create("sans-serif",bold?Typeface.BOLD:Typeface.NORMAL));
        t.setGravity(Gravity.START|Gravity.CENTER_VERTICAL);
        return t;
    }
    private void tap(View v,int color,int radius,Runnable action) {
        v.setBackground(new RippleDrawable(ColorStateList.valueOf(0x3374ae98),shape(color,radius),null));
        v.setMinimumHeight(dp(48));
        v.setFocusable(true);
        v.setOnClickListener(view->action.run());
    }
    private TextView button(int id,boolean primary,Runnable action) {
        TextView t=label(getString(id),16,primary?FOREST:accent,true);
        t.setGravity(Gravity.CENTER);
        tap(t,primary?LIME:tint,16,action);
        pad(t,12,12);
        return t;
    }
    private ImageView icon(int id,int color) {
        ImageView v=new ImageView(this);
        v.setImageResource(id);
        v.setColorFilter(color);
        return v;
    }
    private LinearLayout card() {
        LinearLayout b=box(false);
        pad(b,18,18);
        b.setBackground(shape(paper,22));
        add(body,b,14);
        return b;
    }
    private void link(int dest) {
        LinearLayout row=box(true);
        tap(row,paper,18,()->render(dest));
        pad(row,16,13);
        ImageView v=icon(ICONS[dest],accent);
        v.setBackground(shape(tint,14));
        pad(v,10,10);
        row.addView(v,dp(44),dp(44));
        TextView t=label(getString(TITLES[dest]),17,ink,true);
        pad(t,14,0);
        flex(row,t);
        TextView arrow=label(arabic?"‹":"›",24,muted,false);
        arrow.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        row.addView(arrow);
        add(body,row,10);
    }

    private void render(int dest) {
        page=dest;
        LinearLayout root=box(false);
        root.setLayoutDirection(arabic?View.LAYOUT_DIRECTION_RTL:View.LAYOUT_DIRECTION_LTR);
        root.setBackgroundColor(bg);
        ScrollView scroll=new ScrollView(this);
        root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        body=box(false);
        int edge=Math.max(dp(20),(getResources().getDisplayMetrics().widthPixels-dp(640))/2);
        body.setPadding(edge,dp(18),edge,dp(30));
        scroll.addView(body);
        LinearLayout brand=box(true);
        ImageView logo=new ImageView(this);
        logo.setImageResource(R.drawable.mark);
        logo.setBackground(shape(FOREST,13));
        logo.setClipToOutline(true);
        brand.addView(logo,dp(40),dp(40));
        TextView name=label(getString(R.string.app_name),18,ink,true);
        pad(name,10,0);
        flex(brand,name);
        if (page<0) brand.addView(language());
        else {
            int target=page==NEWS||page==AI?HOME:NEWS;
            ImageView action=icon(target==HOME?R.drawable.ic_home:R.drawable.ic_news,accent);
            action.setContentDescription(getString(TITLES[target]));
            tap(action,paper,24,()->render(target));
            pad(action,12,12);
            brand.addView(action,dp(48),dp(48));
        }
        add(body,brand,0);
        if (page<0) entry();
        else {
            if (page!=HOME) add(body,label(getString(TITLES[page]),28,ink,true),22);
            switch (page) {
                case HOME: home(); break;
                case LIBRARY: info(R.string.reader,R.string.readinfo);
                    add(body,button(R.string.open,true,this::pick),16); break;
                case PLAN: schedule(); break;
                case PREP: checklist(); break;
                case NEWS: info(R.string.nonews,R.string.newsdetail); break;
                case AI: info(R.string.offline,R.string.aidetail); break;
                case ACCOUNT: account(); break;
                default: throw new IllegalArgumentException();
            }
            navigation(root);
        }
        setContentView(root);
    }

    private void navigation(LinearLayout root) {
        LinearLayout bar=box(true);
        bar.setBackgroundColor(paper);
        pad(bar,4,8);
        for (int dest:TABS) {
            boolean selected=page==dest;
            int color=selected?accent:muted;
            TextView t=label(getString(TITLES[dest]),12,color,selected);
            t.setGravity(Gravity.CENTER);
            Drawable d=getDrawable(ICONS[dest]).mutate();
            d.setTint(color);
            t.setCompoundDrawablesWithIntrinsicBounds(null,d,null,null);
            t.setCompoundDrawablePadding(dp(4));
            t.setSelected(selected);
            tap(t,selected?tint:paper,16,()->render(dest));
            pad(t,1,8);
            flex(bar,t);
        }
        add(root,bar,0);
    }
    private TextView language() {
        return button(R.string.language,false,()->{
            prefs.edit().putBoolean("ar",!arabic).apply();
            recreate();
        });
    }
    private TextView theme() {
        return button(dark?R.string.light:R.string.dark,false,()->{
            prefs.edit().putBoolean("dark",!dark).apply();
            recreate();
        });
    }
    private LinearLayout hero(int title,String subtitle) {
        LinearLayout panel=box(false);
        GradientDrawable fill=new GradientDrawable(GradientDrawable.Orientation.TL_BR,
                new int[]{0xff104b44,0xff176258});
        fill.setCornerRadius(dp(26));
        panel.setBackground(fill);
        pad(panel,22,24);
        if(page==INTRO) {
            ImageView campus=new ImageView(this);
            campus.setImageResource(R.drawable.campus);
            campus.setScaleType(ImageView.ScaleType.FIT_CENTER);
            campus.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
            panel.addView(campus,-1,dp(110));
        }
        add(panel,label(getString(title),15,LIME,true),page==INTRO?16:0);
        add(panel,label(subtitle,25,Color.WHITE,true),9);
        add(body,panel,24);
        return panel;
    }
    private void entry() {
        boolean intro=page==INTRO;
        LinearLayout panel=hero(R.string.preview,getString(intro?R.string.intro:R.string.signin));
        add(panel,label(getString(intro?R.string.welcome:R.string.unavailable),16,Color.WHITE,false),15);
        if(!intro) add(panel,button(R.string.portal,false,this::openPortal),14);
        add(panel,button(intro?R.string.next:R.string.guest,true,()->{
            if (intro) render(LOGIN);
            else { prefs.edit().putBoolean("guest",true).apply(); render(HOME); }
        }),24);
        add(body,intro?theme():button(R.string.back,false,()->render(INTRO)),14);
        add(body,label(getString(R.string.credits),14,muted,false),24);
    }
    private void home() {
        String date=new SimpleDateFormat("EEEE، d MMMM".replace('،',arabic?'،':','),locale)
                .format(Calendar.getInstance().getTime());
        LinearLayout panel=hero(R.string.local,date);
        int total=tasks.size(), done=tasks.completed();
        String progress=total==0?getString(R.string.start):getString(R.string.progress,done,total);
        add(panel,label(progress,16,Color.WHITE,false),12);
        if (total>0) {
            ProgressBar p=new ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);
            p.setProgressTintList(ColorStateList.valueOf(LIME));
            p.setMax(total);
            p.setProgress(done);
            add(panel,p,8);
        }
        add(panel,button(R.string.study,true,()->render(PREP)),18);
        add(body,label(getString(R.string.quick),21,ink,true),22);
        for (int dest:new int[]{PLAN,LIBRARY,AI,NEWS}) link(dest);
    }
    private void info(int title,int detail) {
        LinearLayout panel=card();
        ImageView v=icon(ICONS[page],accent);
        panel.addView(v,dp(32),dp(32));
        add(panel,label(getString(title),19,ink,true),12);
        add(panel,label(getString(detail),16,muted,false),8);
    }
    private void openPortal() { startActivity(new Intent(this,Portal.class)); }
    private void account() {
        info(R.string.local,R.string.privacy);
        add(body,button(R.string.portal,true,this::openPortal),12);
        add(body,label(getString(R.string.settings),19,ink,true),20);
        add(body,language(),10);
        add(body,theme(),10);
        add(body,button(R.string.exit,false,()->{
            prefs.edit().remove("guest").apply();
            render(LOGIN);
        }),12);
        add(body,label(getString(R.string.version),15,ink,true),24);
        TextView rights=label(getString(R.string.rights),13,muted,false);
        rights.setTextIsSelectable(true);
        add(body,rights,8);
        add(body,label(getString(R.string.credits),14,muted,false),6);
    }

    private void schedule() {
        LinearLayout b=card();
        add(b,label(getString(R.string.dates),19,ink,true),0);
        Calendar today=Calendar.getInstance();
        Calendar date=weekStart(today);
        SimpleDateFormat fmt=new SimpleDateFormat("EEEE   d MMM",locale);
        for (int i=0;i<7;i++) {
            boolean current=date.get(Calendar.DAY_OF_WEEK)==today.get(Calendar.DAY_OF_WEEK);
            String value=fmt.format(date.getTime());
            if(current) value+="   ·   "+getString(R.string.today);
            TextView day=label(value,16,current?accent:muted,current);
            if(current) day.setBackground(shape(tint,14));
            pad(day,12,8);
            add(b,day,4);
            date.add(Calendar.DATE,1);
        }
        info(R.string.nodata,R.string.nodetail);
    }
    private void checklist() {
        add(body,label(getString(R.string.note),15,muted,false),8);
        if(tasks.size()<100) add(body,button(R.string.add,true,this::newTask),15);
        else add(body,label(getString(R.string.limit),15,muted,false),15);
        if(tasks.size()==0) add(body,label(getString(R.string.empty),17,muted,false),24);
        for (int j=0;j<tasks.size();j++) {
            final int i=j;
            LinearLayout row=box(true);
            row.setBackground(shape(paper,16));
            pad(row,8,6);
            CheckBox c=new CheckBox(this);
            c.setText(tasks.title(i));
            c.setTextColor(ink);
            c.setTextSize(16);
            c.setMinHeight(dp(48));
            c.setButtonTintList(ColorStateList.valueOf(accent));
            c.setChecked(tasks.done(i));
            c.setOnCheckedChangeListener((v,on)->tasks.toggle(i));
            flex(row,c);
            ImageView del=icon(R.drawable.ic_remove,muted);
            del.setContentDescription(getString(R.string.remove)+" "+tasks.title(i));
            tap(del,paper,14,()->new AlertDialog.Builder(this).setTitle(R.string.clear)
                    .setMessage(tasks.title(i)).setNegativeButton(R.string.cancel,null)
                    .setPositiveButton(R.string.remove,(d,w)->{tasks.remove(i);render(PREP);}).show());
            pad(del,12,12);
            row.addView(del,dp(48),dp(48));
            add(body,row,10);
        }
    }
    private void newTask() {
        EditText input=new EditText(this);
        input.setHint(R.string.hint);
        input.setFilters(new InputFilter[]{new InputFilter.LengthFilter(120)});
        input.setMaxLines(3);
        AlertDialog dialog=new AlertDialog.Builder(this).setTitle(R.string.add)
                .setView(input).setNegativeButton(R.string.cancel,null)
                .setPositiveButton(R.string.save,null).show();
        dialog.getButton(DialogInterface.BUTTON_POSITIVE).setOnClickListener(v->{
            String value=clean(input.getText().toString());
            if(value.isEmpty()) {input.setError(getString(R.string.hint));return;}
            tasks.add(value);
            dialog.dismiss();
            render(PREP);
        });
    }
    private void pick() {
        Intent intent=new Intent(Intent.ACTION_OPEN_DOCUMENT).setType("application/pdf")
                .addCategory(Intent.CATEGORY_OPENABLE).putExtra(Intent.EXTRA_LOCAL_ONLY,true);
        try { startActivityForResult(intent,42); }
        catch (ActivityNotFoundException e) { Toast.makeText(this,R.string.failed,Toast.LENGTH_LONG).show(); }
    }
    @Override protected void onActivityResult(int request,int result,Intent data) {
        super.onActivityResult(request,result,data);
        if (request==42 && result==RESULT_OK && data!=null) {
            Uri uri=data.getData();
            if(uri==null || !"content".equals(uri.getScheme())) {
                Toast.makeText(this,R.string.failed,Toast.LENGTH_LONG).show();
                return;
            }
            reader=new Reader(this,uri);
        }
    }
}
