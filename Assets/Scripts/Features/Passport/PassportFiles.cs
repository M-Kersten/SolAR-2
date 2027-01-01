using System;
using System.IO;
using System.Linq;
using UnityEngine;

/// <summary>
/// The save files: one for every passport on the counter of the kiosk. On the headset they are in
/// Android/data/(name of the app)/files/Passports, so they can be copied to a computer and back.
/// </summary>
public static class PassportFiles
{
    /// <summary>As many as there are passports on the counter.</summary>
    public const int Count = 3;

    private const string ChosenKey = "PassportNumber";
    /// <summary>The new version of a file, until it is complete.</summary>
    private const string Unfinished = ".new";
    private const string Broken = ".broken";

    // Before there were files, one journey was kept here
    private const string OldTripsKey = "PassportTrips";
    private const string OldPlacesKey = "PassportPlaces";
    private const string OldAnswersKey = "PassportAnswers";
    private const string OldTold = "Told";

    private static string Folder => Path.Combine(Application.persistentDataPath, "Passports");

    /// <summary>The passport of the last session, from 1.</summary>
    public static int Chosen
    {
        get => Mathf.Clamp(PlayerPrefs.GetInt(ChosenKey, 1), 1, Count);
        set
        {
            PlayerPrefs.SetInt(ChosenKey, value);
            PlayerPrefs.Save();
        }
    }

    /// <summary>All passports in their order. Somebody who has never used one finds it empty.</summary>
    public static SavedPassport[] ReadAll()
    {
        var passports = Enumerable.Range(1, Count).Select(Read).ToArray();
        TakeOver(passports);
        return passports;
    }

    /// <summary>
    /// First in a new file, which then takes the place of the old one. So when the headset goes off in between, there is
    /// always one that is complete.
    /// </summary>
    public static bool Write(int number, SavedPassport passport)
    {
        var path = PathOf(number);
        try
        {
            Directory.CreateDirectory(Folder);
            File.WriteAllText(path + Unfinished, JsonUtility.ToJson(passport, true));
            File.Delete(path);
            File.Move(path + Unfinished, path);
            return true;
        }
        catch (Exception exception) when (exception is IOException or UnauthorizedAccessException)
        {
            // The player can go on. Only what is new now is gone after this session
            Debug.LogException(exception);
            return false;
        }
    }

    private static string PathOf(int number) => Path.Combine(Folder, $"passport-{number}.json");

    private static SavedPassport Read(int number)
    {
        var path = PathOf(number);
        return TryRead(path) ?? TryRead(path + Unfinished) ?? new SavedPassport();
    }

    private static SavedPassport TryRead(string path)
    {
        if (!File.Exists(path))
            return null;

        try
        {
            return JsonUtility.FromJson<SavedPassport>(File.ReadAllText(path));
        }
        catch (ArgumentException)
        {
            // Kept, because maybe somebody can still repair it
            Debug.LogWarning($"This passport can't be read: {path}");
            File.Delete(path + Broken);
            File.Move(path, path + Broken);
            return null;
        }
        catch (Exception exception) when (exception is IOException or UnauthorizedAccessException)
        {
            Debug.LogException(exception);
            return null;
        }
    }

    /// <summary>The journey from a version without files goes in the first empty passport, once.</summary>
    private static void TakeOver(SavedPassport[] passports)
    {
        var answers = ReadOld(OldAnswersKey);
        var empty = Array.FindIndex(passports, passport => passport.Answers.Length == 0);
        // Without an answer the story still has to begin, so there is nothing to keep
        if (answers.Length > 0)
        {
            if (empty < 0)
                return;

            passports[empty] = new SavedPassport
            {
                Trips = ReadOld(OldTripsKey),
                Places = ReadOld(OldPlacesKey),
                Answers = answers.Where(answer => answer != OldTold).ToArray(),
                IsStoryTold = answers.Contains(OldTold)
            };
            if (!Write(empty + 1, passports[empty]))
                return;

            Chosen = empty + 1;
        }

        PlayerPrefs.DeleteKey(OldTripsKey);
        PlayerPrefs.DeleteKey(OldPlacesKey);
        PlayerPrefs.DeleteKey(OldAnswersKey);
        PlayerPrefs.Save();
    }

    private static string[] ReadOld(string key) => PlayerPrefs.GetString(key).Split(',', StringSplitOptions.RemoveEmptyEntries);
}
