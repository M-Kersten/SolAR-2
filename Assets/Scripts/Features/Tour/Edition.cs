#if UNITY_EDITOR
using UnityEditor;
#endif

/// <summary>
/// Which version of the game this is: the full one, or a short demo for one player after another. A build is a demo when it
/// is made with "Build/Quest APK (demo)". In the editor "SolAR/Play the demo" switches it.
/// </summary>
public static class Edition
{
#if UNITY_EDITOR
    private const string DemoMenu = "SolAR/Play the demo";
    private const string OpenMenu = "SolAR/Open all planets";
    private const string DemoSetting = "SolAR.Demo";
    private const string OpenSetting = "SolAR.OpenAllPlanets";

    public static bool IsDemo
    {
        get => IsOn(DemoSetting);
        set => Set(DemoSetting, value);
    }

    /// <summary>To try a planet without making the trips before it. Never in a build.</summary>
    public static bool OpensAllPlanets
    {
        get => IsOn(OpenSetting);
        set => Set(OpenSetting, value);
    }

    // Only for this project on this computer
    private static bool IsOn(string setting) => EditorUserSettings.GetConfigValue(setting) == bool.TrueString;

    private static void Set(string setting, bool isOn) => EditorUserSettings.SetConfigValue(setting, isOn.ToString());

    [MenuItem(DemoMenu)]
    private static void SwitchDemo() => IsDemo = !IsDemo;

    [MenuItem(DemoMenu, true)]
    private static bool ShowDemo() => Show(DemoMenu, IsDemo);

    [MenuItem(OpenMenu)]
    private static void SwitchOpen() => OpensAllPlanets = !OpensAllPlanets;

    [MenuItem(OpenMenu, true)]
    private static bool ShowOpen() => Show(OpenMenu, OpensAllPlanets);

    private static bool Show(string menu, bool isOn)
    {
        Menu.SetChecked(menu, isOn);
        return !EditorApplication.isPlaying;
    }
#else
    public static bool OpensAllPlanets => false;
#if SOLAR_DEMO
    public static bool IsDemo => true;
#else
    public static bool IsDemo => false;
#endif
#endif
}
