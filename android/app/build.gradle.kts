import java.util.Properties

plugins {
    id("com.android.application")
}

// ---- App configuration (change the site URL / colours here) ----
val siteHost = "germanboost.xyz"
val launchUrl = "https://$siteHost/?utm_source=android_app"
val themeColor = "#D21F2B"
val navColor = "#0F1218"
val splashBg = "#0F1218"

// Release signing: read from android/keystore.properties (git-ignored). See README.
val keystoreProps = Properties().apply {
    val f = rootProject.file("keystore.properties")
    if (f.exists()) f.inputStream().use { load(it) }
}

android {
    namespace = "xyz.germanboost.app"
    compileSdk = 36

    defaultConfig {
        applicationId = "xyz.germanboost.app"
        minSdk = 24
        targetSdk = 36
        versionCode = 1
        versionName = "1.0.0"

        manifestPlaceholders += mapOf(
            "hostName" to siteHost,
            "launchUrl" to launchUrl,
            "themeColor" to themeColor,
            "navigationColor" to navColor,
            "splashScreenBackground" to splashBg,
        )
    }

    signingConfigs {
        if (keystoreProps.getProperty("storeFile") != null) {
            create("release") {
                storeFile = rootProject.file(keystoreProps.getProperty("storeFile"))
                storePassword = keystoreProps.getProperty("storePassword")
                keyAlias = keystoreProps.getProperty("keyAlias")
                keyPassword = keystoreProps.getProperty("keyPassword")
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.findByName("release")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

dependencies {
    implementation("com.google.androidbrowserhelper:androidbrowserhelper:2.8.0")
}
