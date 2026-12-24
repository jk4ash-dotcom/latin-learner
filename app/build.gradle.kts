plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
    id("org.jetbrains.kotlin.plugin.serialization")
}

val releaseSigningTasks = listOf(
    "build", "assemble", "assembleRelease", "bundle", "bundleRelease", "packageRelease",
    "packageReleaseBundle", "packageReleaseUniversalApk", "signReleaseBundle", "signingConfigWriterRelease",
)

fun releaseSigningRequested(typedNames: List<String>): Boolean = typedNames.any { typed ->
    val humps = typed.substringAfterLast(':').split(Regex("(?=[A-Z])")).filter { it.isNotEmpty() }
    val abbreviation = Regex(humps.joinToString("[a-z0-9]*") { Regex.escape(it) } + "[a-zA-Z0-9]*")
    releaseSigningTasks.any { abbreviation.matches(it) }
}

android {
    namespace = "com.latinpoc.learner"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.latinpoc.learner"
        minSdk = 26
        targetSdk = 35
        versionCode = 69
        versionName = "0.1.68-poc"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
        val gitShaProvider = providers.exec {
            commandLine("git", "rev-parse", "--short=12", "HEAD")
            isIgnoreExitValue = true
        }.standardOutput.asText
        val gitSha = gitShaProvider.get().trim().ifBlank { "uncommitted" }
        buildConfigField("String", "GIT_SHA", "\"$gitSha\"")
    }

    signingConfigs {
        create("release") {
            val keystorePath = providers.environmentVariable("LATIN_KEYSTORE").orNull
            if (!keystorePath.isNullOrBlank()) storeFile = File(keystorePath)
            if (releaseSigningRequested(gradle.startParameter.taskNames)) {
                val passwordFile = providers.environmentVariable("LATIN_KEYSTORE_PASSWORD_FILE").orNull?.let(::File)
                if (passwordFile != null && passwordFile.canRead()) {
                    val password = passwordFile.readText().replace(Regex("\r?\n$"), "")
                    storePassword = password
                    keyPassword = password
                }
            }
            keyAlias = providers.environmentVariable("LATIN_KEY_ALIAS").orNull?.ifBlank { null } ?: "latin-learner"
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("release")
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
        unitTests.all {
            it.maxHeapSize = "1536m"
        }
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
            for (book in listOf("Gen", "Exo")) {
                require(has("assets/data/books/$book.json.gz") || has("assets/data/books/$book.json")) { "APK missing $book pack" }
            }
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

abstract class RequireReleaseSigning : DefaultTask() {
    @get:Internal
    abstract val keystore: Property<String>

    @get:Internal
    abstract val passwordFile: Property<String>

    @TaskAction
    fun check() {
        val missing = listOf("LATIN_KEYSTORE" to keystore, "LATIN_KEYSTORE_PASSWORD_FILE" to passwordFile)
            .filter { (_, v) -> !v.isPresent || v.get().isBlank() || !File(v.get()).let { f -> f.isFile && f.canRead() } }
            .map { it.first }
        require(missing.isEmpty()) {
            "Release signing is not configured: ${missing.joinToString()} must name a readable file. " +
                "Set LATIN_KEYSTORE and LATIN_KEYSTORE_PASSWORD_FILE (optional LATIN_KEY_ALIAS, default latin-learner). " +
                "Release artifacts are never signed with the debug key."
        }
    }
}

val requireReleaseSigning = tasks.register<RequireReleaseSigning>("requireReleaseSigning") {
    group = "verification"
    description = "Fail release packaging and signing unless LATIN_KEYSTORE and LATIN_KEYSTORE_PASSWORD_FILE name readable files"
    keystore.set(providers.environmentVariable("LATIN_KEYSTORE"))
    passwordFile.set(providers.environmentVariable("LATIN_KEYSTORE_PASSWORD_FILE"))
}

val releaseArtifactTask = Regex("(package|bundle|sign|signingConfigWriter)Release(Bundle|UniversalApk)?")
tasks.matching { releaseArtifactTask.matches(it.name) }.configureEach {
    dependsOn(requireReleaseSigning)
    notCompatibleWithConfigurationCache("a reused configuration cache entry would keep the signing password")
}

gradle.taskGraph.whenReady {
    val signs = allTasks.any { it.project == project && releaseArtifactTask.matches(it.name) }
    check(!signs || releaseSigningRequested(gradle.startParameter.taskNames)) {
        "Release signing was requested through a task name this build cannot resolve before the task graph. " +
            "Type the full task name, for example assembleRelease."
    }
}

val checkNoKeyMaterial = tasks.register<Exec>("checkNoKeyMaterial") {
    group = "verification"
    description = "Fail if git tracks a keystore, private key or password file; fails when git cannot list files"
    workingDir = rootProject.projectDir
    commandLine("python3", "tools/check_no_key_material.py")
    outputs.upToDateWhen { false }
}

tasks.named("check") {
    dependsOn("verifyDebugApkAssets", "pipelineTests", checkNoKeyMaterial)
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

