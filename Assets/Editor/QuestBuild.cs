using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

/// <summary>
/// Builds the Quest APK from the menu or from the command line:
/// Unity -batchmode -quit -projectPath . -buildTarget Android -executeMethod QuestBuild.Build
/// Optional arguments: -demo, -apk path, -scenes a.unity;b.unity, -development
/// </summary>
public static class QuestBuild
{
    private const string DefaultApk = "Builds/SolAR.apk";
    private const string DefaultDemoApk = "Builds/SolAR-demo.apk";
    /// <summary>See <see cref="Edition"/>.</summary>
    private const string DemoSymbol = "SOLAR_DEMO";

    [MenuItem("Build/Quest APK")]
    public static void Build() => Build(Environment.GetCommandLineArgs().Contains("-demo"));

    [MenuItem("Build/Quest APK (demo)")]
    public static void BuildDemo() => Build(true);

    private static void Build(bool isDemo)
    {
        var apk = Argument("-apk") ?? (isDemo ? DefaultDemoApk : DefaultApk);
        var scenes = Argument("-scenes")?.Split(';')
            ?? EditorBuildSettings.scenes.Where(scene => scene.enabled).Select(scene => scene.path).ToArray();
        var development = Environment.GetCommandLineArgs().Contains("-development");

        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(apk)));

        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = scenes,
            locationPathName = apk,
            target = BuildTarget.Android,
            targetGroup = BuildTargetGroup.Android,
            extraScriptingDefines = isDemo ? new[] { DemoSymbol } : Array.Empty<string>(),
            options = development ? BuildOptions.Development : BuildOptions.None
        });

        var summary = report.summary;
        Debug.Log($"[SolAR] Build {summary.result}: {summary.totalErrors} errors, " +
                  $"{summary.totalSize / 1048576f:F1} MB, {summary.totalTime.TotalSeconds:F0} s, {apk}");

        if (Application.isBatchMode && summary.result != BuildResult.Succeeded)
            EditorApplication.Exit(1);
    }

    private static string Argument(string name)
    {
        var arguments = Environment.GetCommandLineArgs();
        var index = Array.IndexOf(arguments, name);
        return index >= 0 && index + 1 < arguments.Length ? arguments[index + 1] : null;
    }
}
