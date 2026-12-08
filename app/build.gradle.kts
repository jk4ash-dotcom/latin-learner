plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
    id("org.jetbrains.kotlin.plugin.serialization")
}

android {
    namespace = "com.latinpoc.learner"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.latinpoc.learner"
        minSdk = 26
        targetSdk = 35
        versionCode = 21
        versionName = "0.1.20-poc"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
        val gitShaProvider = providers.exec {
            commandLine("git", "rev-parse", "--short=12", "HEAD")
            isIgnoreExitValue = true
        }.standardOutput.asText
        val gitSha = gitShaProvider.get().trim().ifBlank { "uncommitted" }
        buildConfigField("String", "GIT_SHA", "\"$gitSha\"")
    }

    val keystorePath = providers.environmentVariable("LATIN_KEYSTORE").orNull
    val passwordFile = providers.environmentVariable("LATIN_KEYSTORE_PASSWORD_FILE").orNull
    val aliasName = providers.environmentVariable("LATIN_KEY_ALIAS").orNull ?: "latin-learner"

    signingConfigs {
        if (keystorePath != null && passwordFile != null) {
            create("release") {
                val password = file(passwordFile).readText().trim()
                storeFile = file(keystorePath)
                storePassword = password
                keyAlias = aliasName
                keyPassword = password
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfigs.findByName("release")?.let { signingConfig = it }
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }

    dependenciesInfo {
        includeInApk = false
        includeInBundle = false
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }

    buildFeatures {
        compose = true
        buildConfig = true
    }

    packaging {
        resources {
            excludes += "/META-INF/{AL2.0,LGPL2.1}"
        }
    }

    androidResources {
        noCompress += "gz"
    }

    testOptions {
        unitTests.isIncludeAndroidResources = true
    }
}

fun verifyApkAssets(taskName: String, apkRel: String, assembleTask: String) {
    tasks.register(taskName) {
        group = "verification"
        description = "Assert catalog/glosses/book assets exist inside $apkRel"
        dependsOn(assembleTask)
        doLast {
            val apk = layout.buildDirectory.file(apkRel).get().asFile
            require(apk.isFile) { "Missing APK: $apk" }
            val proc = ProcessBuilder("unzip", "-Z1", apk.absolutePath)
                .redirectErrorStream(true)
                .start()
            val names = proc.inputStream.bufferedReader().readLines().filter { it.isNotBlank() }.toSet()
            val code = proc.waitFor()
            require(code == 0) { "unzip -Z1 failed ($code) on $apk" }
            fun has(path: String) = path in names
            require(has("assets/data/catalog.json")) { "APK missing assets/data/catalog.json" }
            val glossOk = has("assets/data/glosses.json.gz") || has("assets/data/glosses.json")
            require(glossOk) { "APK missing glosses" }
            val genOk = has("assets/data/books/Gen.json.gz") || has("assets/data/books/Gen.json")
            require(genOk) { "APK missing Genesis pack" }
            logger.lifecycle("$taskName OK")
        }
    }
}

verifyApkAssets("verifyDebugApkAssets", "outputs/apk/debug/app-debug.apk", "assembleDebug")
verifyApkAssets("verifyReleaseApkAssets", "outputs/apk/release/app-release.apk", "assembleRelease")

tasks.register<Exec>("pipelineTests") {
    group = "verification"
    description = "Run the Python pack-pipeline tests, including regenerate-and-compare of the shipped pack"
    workingDir = rootProject.projectDir
    commandLine("python3", "-m", "unittest", "discover", "-s", "tools/pipeline", "-p", "test_*.py")
}

val requireReleaseSigning by tasks.registering {
    group = "verification"
    description = "Fail packageRelease unless LATIN_KEYSTORE and LATIN_KEYSTORE_PASSWORD_FILE name readable files"
    val keystore = providers.environmentVariable("LATIN_KEYSTORE")
    val password = providers.environmentVariable("LATIN_KEYSTORE_PASSWORD_FILE")
    doLast {
        val missing = listOf("LATIN_KEYSTORE" to keystore, "LATIN_KEYSTORE_PASSWORD_FILE" to password)
            .filter { (_, v) -> !v.isPresent || !file(v.get()).isFile }
            .map { it.first }
        require(missing.isEmpty()) {
            "Release signing is not configured: ${missing.joinToString()} must name an existing file. " +
                "Set LATIN_KEYSTORE and LATIN_KEYSTORE_PASSWORD_FILE (optional LATIN_KEY_ALIAS, default latin-learner). " +
                "Release APKs are never signed with the debug key."
        }
    }
}

tasks.matching { it.name == "packageRelease" }.configureEach { dependsOn(requireReleaseSigning) }

tasks.named("check") {
    dependsOn("verifyDebugApkAssets", "pipelineTests")
}

configurations.configureEach {
    exclude(group = "androidx.profileinstaller", module = "profileinstaller")
}

dependencies {
    val composeBom = platform("androidx.compose:compose-bom:2024.10.01")
    implementation(composeBom)
    androidTestImplementation(composeBom)

    implementation("androidx.core:core-ktx:1.15.0")
    implementation("androidx.activity:activity-compose:1.9.3")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.7")
    implementation("androidx.lifecycle:lifecycle-runtime-compose:2.8.7")

    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.ui:ui-tooling-preview")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.material:material-icons-extended")

    implementation("androidx.navigation:navigation-compose:2.8.4")

    compileOnly("androidx.startup:startup-runtime:1.1.1")

    implementation("org.jetbrains.kotlinx:kotlinx-serialization-json:1.7.3")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.9.0")

    testImplementation("junit:junit:4.13.2")
    testImplementation("org.robolectric:robolectric:4.14.1")
    testImplementation("androidx.compose.ui:ui-test-junit4")
    debugImplementation("androidx.compose.ui:ui-test-manifest")
}
