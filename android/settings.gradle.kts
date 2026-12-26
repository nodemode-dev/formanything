pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

org.apache.tools.ant.DirectoryScanner.removeDefaultExclude("**/.gitignore")
org.apache.tools.ant.DirectoryScanner.removeDefaultExclude("**/.gitattributes")

rootProject.name = "formanything-android"
include(":app")
