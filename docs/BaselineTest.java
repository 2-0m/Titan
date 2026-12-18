package com.dark.ps;

import org.junit.Test;

import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.zip.ZipFile;

import static org.junit.Assert.*;

/** Offline build regressions for the pinned upstream snapshot. */
public class BaselineTest {
    private static final Path ASSETS = Path.of("src/main/assets");

    @Test public void backendMatchesReviewedPayload() throws Exception {
        Path file = ASSETS.resolve("backend.zip");
        byte[] hash = MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(file));
        assertEquals("a09f390facd8aa0c330d1972b9f05a912c9c80ce53c2a38e0f0ed264622a4ea4",
                HexFormat.of().formatHex(hash));
        try (ZipFile zip = new ZipFile(file.toFile())) {
            assertEquals(1183, zip.size());
            assertNotNull(zip.getEntry("main.py"));
            assertNotNull(zip.getEntry("webui/engine.py"));
        }
    }

    @Test public void bundledNoticesPreserveOriginalBytes() throws Exception {
        for (String name : new String[]{"LICENSE", "NOTICE", "LICENSES/Apache-2.0.txt"}) {
            Path original = Path.of("..", name);
            assertArrayEquals(name, Files.readAllBytes(original),
                    Files.readAllBytes(ASSETS.resolve("legal").resolve(original.getFileName())));
        }
    }

    @Test public void offlineBootstrapResourcesArePresent() throws Exception {
        for (String name : new String[]{"connect.html", "www/app.js", "www/app.css",
                "www/apk-native.js", "../python/titan_boot.py"}) {
            assertTrue(name, Files.size(ASSETS.resolve(name)) > 0);
        }
    }
}
