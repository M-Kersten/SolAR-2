using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

/// <summary>
/// The first page of the passport: the question of the story, who has answered it, and who is next. Only the last answer is
/// large, and what comes next is red. When the story is over there is one empty place left. The layout is in StoryPage.uxml,
/// the places of the lines are here in millimetres on the paper.
/// </summary>
public class StoryPage
{
    private const string FirstTask = "We start here!";
    private const string Task = "Who lives there?";
    private const string LastTask = "Tell Sputnik!";
    private const string OpenEnd = "Who is next?";

    // From the top of the page
    private const float Top = 40.2f;
    private const float Bottom = 136.9f;
    private const float AskerBottom = 36.8f;
    private const float LargeRow = 19.6f;
    private const float LastRow = 14;
    /// <summary>There are more of these than fit when nobody has answered yet, and then they are lower.</summary>
    private const float SmallRow = 11.5f;

    // From the left
    private const float PictureX = 16.5f;
    private const float InkX = 104.5f;
    private const float InkStep = 12;

    private const float LargePortrait = 16.4f;
    private const float SmallPortrait = 10.4f;
    private const float NextPlanet = 10.6f;
    private const float LaterPlanet = 9;
    private const float InkSize = 8.4f;
    private const float InkHeight = 4.6f;

    // The dots from one line to the next
    private const float DotRadius = .42f;
    private const float DotDistance = 1.9f;
    private const float RoomAroundPicture = 1;

    private enum Kind { Answered, Latest, Next, Later, Open }

    /// <summary>
    /// Usually one planet. Somebody who the player met twice is one line at the end, and the empty place is for nobody yet.
    /// </summary>
    private readonly struct Row
    {
        public readonly Kind Kind;
        public readonly PassportFriend[] Friends;

        public Row(Kind kind, params PassportFriend[] friends)
        {
            Kind = kind;
            Friends = friends;
        }

        public PassportFriend Friend => Friends[^1];
        public bool IsAnswered => Kind is Kind.Answered or Kind.Latest;

        /// <summary>0 when it shares the rest of the page with the others.</summary>
        public float Height => Kind switch
        {
            Kind.Latest or Kind.Next => LargeRow,
            Kind.Open => LastRow,
            _ => 0
        };

        public float PictureRadius => Kind switch
        {
            Kind.Latest => LargePortrait / 2,
            Kind.Next => 7.8f,
            _ => SmallPortrait / 2
        };
    }

    private readonly PassportInfo _info;
    private readonly VisualElement _page;
    private readonly VisualElement _pictures;
    private readonly VisualElement _words;

    public StoryPage(VisualElement page, PassportInfo info)
    {
        _page = page;
        _info = info;
        _pictures = page.Q("pictures");
        _words = page.Q("words");
    }

    /// <param name="answers">The planets where somebody has answered, from the first to the last one</param>
    /// <param name="next">Where the next answer is, or null</param>
    /// <param name="isTold">The one who asked has heard all answers</param>
    public void Draw(IReadOnlyList<PlanetName> answers, PlanetInfo next, bool isTold)
    {
        var asker = _info.Friends[0];
        var isAsked = answers.Contains(asker.Planet.Name);
        var question = (isAsked ? _info.Question : _info.FirstQuestion).Split('\n');
        _page.Q<Label>("first-line").text = question[0];
        _page.Q<Label>("second-line").text = question[1];
        _page.Q("asker").style.backgroundImage = isAsked ? _info.Asker : _info.FirstAsker;

        var rows = MakeRows(answers, next, isTold, isAsked);
        var left = Bottom - Top - rows.Sum(row => row.Height);
        var small = Mathf.Min(SmallRow, left / Mathf.Max(1, rows.Count(row => row.Height == 0)));
        var top = Top;
        var above = AskerBottom;
        foreach (var row in rows)
        {
            var height = row.Height > 0 ? row.Height : small;
            var middle = top + height / 2;
            DrawDots(above, middle - row.PictureRadius - RoomAroundPicture, row.Kind is Kind.Later or Kind.Open);
            DrawRow(row, middle, isAsked);
            above = middle + row.PictureRadius + RoomAroundPicture;
            top += height;
        }
    }

    private Row[] MakeRows(IReadOnlyList<PlanetName> answers, PlanetInfo next, bool isTold, bool isAsked)
    {
        // Who asked is above the lines. As long as nobody asked anything, the journey starts there
        var asker = _info.Friends[0];
        var friends = isAsked ? _info.Friends.Skip(1) : _info.Friends;
        var goesHome = _info.Friends.All(friend => answers.Contains(friend.Planet.Name));
        if (!goesHome)
            return friends.Select(friend => new Row(KindOf(friend), friend)).ToArray();

        // Then there is room for the way home when everybody has one line
        var met = friends
            .GroupBy(friend => friend.Name)
            .Select(same => new Row(!isTold && same.Contains(_info.Friends[^1]) ? Kind.Latest : Kind.Answered, same.ToArray()))
            .Append(new Row(isTold ? Kind.Latest : Kind.Next, asker));
        return (isTold ? met.Append(new Row(Kind.Open)) : met).ToArray();

        Kind KindOf(PassportFriend friend)
        {
            if (friend.Planet == next)
                return Kind.Next;
            if (!answers.Contains(friend.Planet.Name))
                return Kind.Later;

            return friend.Planet.Name == answers[^1] ? Kind.Latest : Kind.Answered;
        }
    }

    private void DrawRow(Row row, float y, bool isAsked)
    {
        if (row.IsAnswered)
        {
            DrawAnswer(row, y);
            return;
        }

        if (row.Kind == Kind.Open)
        {
            _pictures.AddCircle("story__portrait", new Vector2(PictureX, y), row.PictureRadius);
            AddWords(OpenEnd, "story__open", y);
            return;
        }

        var friend = row.Friend;
        var isNext = row.Kind == Kind.Next;
        var planet = friend.Planet.Name.ToString();
        var picture = _pictures.AddMark("story__planet", new Vector2(PictureX, y), (isNext ? NextPlanet : LaterPlanet) * friend.Size);
        picture.style.backgroundImage = friend.Outline;
        picture.EnableInClassList("story__planet--next", isNext);
        if (!isNext)
        {
            AddWords(planet, "story__name--later", y);
            return;
        }

        var pencil = new VisualElement();
        pencil.AddToClassList("story__pencil");
        pencil.style.top = y;
        _pictures.Add(pencil);
        AddWords(planet, "story__name--next", y);
        var isHome = friend == _info.Friends[0];
        AddWords(isHome ? isAsked ? LastTask : FirstTask : Task, "story__task", y);
    }

    private void DrawAnswer(Row row, float y)
    {
        var isLatest = row.Kind == Kind.Latest;
        var portrait = _pictures.AddCircle("story__portrait", new Vector2(PictureX, y), row.PictureRadius);
        portrait.style.backgroundImage = row.Friend.Portrait;
        AddWords(row.Friend.Name, isLatest ? "story__name--latest" : "story__name", y);
        if (isLatest)
            AddWords(row.Friend.Answer, "story__answer", y);

        for (var i = 0; i < row.Friends.Length; i++)
        {
            var friend = row.Friends[^(i + 1)];
            var place = new Vector2(InkX - i * InkStep, isLatest ? y - InkHeight : y);
            _pictures.AddMark("story__ink", place, InkSize * friend.Size).style.backgroundImage = friend.Ink;
        }
    }

    /// <summary>The style sheet knows how far above or below the middle of the line they are.</summary>
    private void AddWords(string words, string style, float y)
    {
        var label = new Label(words);
        label.AddToClassList("story__words");
        label.AddToClassList(style);
        label.style.top = y;
        _words.Add(label);
    }

    private void DrawDots(float from, float to, bool isLater)
    {
        if (to <= from)
            return;

        var count = Mathf.Max(1, Mathf.RoundToInt((to - from) / DotDistance));
        for (var i = 0; i <= count; i++)
        {
            var place = new Vector2(PictureX, Mathf.Lerp(from, to, (float)i / count));
            _pictures.AddCircle(isLater ? "story__dot" : "story__dot--travelled", place, DotRadius);
        }
    }
}
