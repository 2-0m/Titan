package app.cste.student;
import org.junit.Test;
import static org.junit.Assert.*;
import java.util.Calendar;

public class StudyTest {
    @Test public void loginBackDoesNotEnterGuestMode() {
        assertEquals(Study.INTRO,Study.back(Study.LOGIN));
        assertEquals(Study.INTRO,Study.back(Study.INTRO));
    }
    @Test public void allDestinationsReturnHome() {
        for(int i=Study.LIBRARY;i<=Study.ACCOUNT;i++) assertEquals(Study.HOME,Study.back(i));
    }
    @Test public void whitespaceCannotCreateTasks() {
        assertEquals("",Study.clean("   "));
        assertEquals("درس اليوم",Study.clean(" درس   اليوم "));
    }
    @Test public void saturdayWeekCrossesYear() {
        Calendar date=Calendar.getInstance();
        date.set(2026,0,1);
        Calendar start=Study.weekStart(date);
        assertEquals(Calendar.SATURDAY,start.get(Calendar.DAY_OF_WEEK));
        assertEquals(2025,start.get(Calendar.YEAR));
        assertEquals(27,start.get(Calendar.DATE));
        assertEquals(1,date.get(Calendar.DATE));
    }
}
