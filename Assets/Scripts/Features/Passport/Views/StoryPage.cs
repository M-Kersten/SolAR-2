using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

/// <summary>
/// The first page of the passport: the question of the story, and the whole journey as a route with a stop for every planet. Who
/// has answered is there with their portrait and what they said, and what comes next is red. When everybody has answered the
/// route goes back to who asked it. The layout is in StoryPage.uxml, the places of the stops are here in millimetres on the
/// paper.
/// </summary>
public class StoryPage
{
    private const string FirstTask = "We start here!";
    private const string Task = "Who lives there?";
    private const string LastTask = "Tell Sputnik!";
    private const string OpenEnd = "Who is next?";

    // The middle of the pictures. Four stops along the top to the right, and four back below them
    private static readonly float[] Columns = { 37, 97, 158, 216 };
    private const float TopRow = 42;
    private const float BottomRow = 101;
    /// <summary>The first one below, beside the arrow to the next page.</summary>
    private const int StopAtArrow = 4;

    private const float PictureSize = 21;
    private const float NextPlanet = 17;
    private const float LaterPlanet = 14.6f;

    // Below the middle of the picture. PassportPage.shader writes a new answer in these lines
    private const float NameTop = 12.1f;
    private const float FirstLineTop = 22.6f;
    private const float LineHeight = 9.4f;
    private const int LongestSingleLine = 11;

    // Beside the picture
    private static readonly Vector2 InkPlace = new(-15.8f, 5.7f);
    private const float InkSize = 8.4f;
    private static readonly Vector2 PhotoPlace = new(13.3f, 5.1f);

    // The dots between the stops
    private const float DotRadius = .65f;
    private const float DotDistance = 3.4f;
    private const float RoomAroundPicture = 13.5f;
    /// <summary>How far a line between two stops bends up.</summary>
    private const float Bow = 4.7f;
    private const int Steps = 60;

    private enum Kind { Answered, Next, Later }

    private readonly PassportModel _passport;
    private readonly PassportInfo _info;
    private readonly VisualElement _page;
    private readonly VisualElement _route;
    private readonly VisualElement _pictures;
    private readonly VisualElement _words;

    public StoryPage(VisualElement page, PassportModel passport)
    {
        _page = page;
        _passport = passport;
        _info = passport.Info;
        _route = page.Q("route");
        _pictures = page.Q("pictures");
        _words = page.Q("words");
    }

    /// <summary>The middle of the picture of a stop, from the upper left corner in millimetres.</summary>
    public static Vector2 PlaceOf(int stop)
    {
        return stop < Columns.Length
            ? new Vector2(Columns[stop], TopRow)
            : new Vector2(Columns[2 * Columns.Length - 1 - stop], BottomRow);
    }

    /// <param name="answers">The planets where somebody has answered, from the first to the last one</param>
    /// <param name="next">Where the next answer is, or null</param>
    /// <param name="isTold">The one who asked has heard all answers</param>
    public void Draw(IReadOnlyList<PlanetName> answers, PlanetInfo next, bool isTold)
    {
        var friends = _info.Friends;
        DrawQuestion(answers.Contains(friends[0].Planet.Name), isTold);

        var goesHome = friends.All(friend => answers.Contains(friend.Planet.Name));
        for (var i = 0; i < friends.Length; i++)
        {
            var kind = KindOf(friends[i]);
            if (i > 0)
                DrawLine(i, kind == Kind.Later);
            if (kind == Kind.Answered)
                DrawAnswer(friends[i], i, i == 0 && goesHome && !isTold);
            else
                DrawPlanet(friends[i], i, kind == Kind.Next);
        }

        if (goesHome)
            DrawWayHome();

        Kind KindOf(PassportFriend friend)
        {
            if (answers.Contains(friend.Planet.Name))
                return Kind.Answered;
            return friend.Planet == next ? Kind.Next : Kind.Later;
        }
    }

    /// <summary>When the story is told there is a new question, and an empty place for who asks it.</summary>
    private void DrawQuestion(bool isAsked, bool isTold)
    {
        var question = isTold ? Translation.Of(OpenEnd) : Translation.Of(isAsked ? _info.Question : _info.FirstQuestion);
        _page.Q<Label>("question").text = question.Replace('\n', ' ');
        var asker = _page.Q("asker");
        asker.EnableInClassList("story__asker--open", isTold);
        if (!isTold)
            asker.style.backgroundImage = isAsked ? _info.Asker : _info.FirstAsker;
    }

    private void DrawAnswer(PassportFriend friend, int stop, bool isHome)
    {
        var place = PlaceOf(stop);
        var portrait = _pictures.AddCircle("story__portrait", place, PictureSize / 2);
        portrait.style.backgroundImage = friend.Portrait;
        AddWords(friend.Name, "story__name", place + Vector2.up * NameTop);
        AddLines(isHome ? LastTask : friend.Answer, isHome ? "story__task" : "story__answer", stop);
        if (isHome)
            AddPencil(place);
        else
            _pictures.AddMark("story__ink", place + InkPlace, InkSize * friend.Size).style.backgroundImage = friend.Ink;

        if (_passport.NewLessonOf(friend.Planet) is { } lesson)
            AddPhoto(lesson, place + PhotoPlace);
    }

    private void DrawPlanet(PassportFriend friend, int stop, bool isNext)
    {
        var place = PlaceOf(stop);
        var picture = _pictures.AddMark("story__planet", place, (isNext ? NextPlanet : LaterPlanet) * friend.Size);
        picture.style.backgroundImage = friend.Outline;
        picture.EnableInClassList("story__planet--next", isNext);
        AddWords(friend.Planet.Name.ToString(), isNext ? "story__name--next" : "story__name--later", place + Vector2.up * NameTop);
        if (!isNext)
            return;

        AddPencil(place);
        AddLines(stop == 0 ? FirstTask : Task, "story__task", stop);
    }

    private void AddPencil(Vector2 place)
    {
        var pencil = new VisualElement();
        pencil.AddToClassList("story__pencil");
        pencil.style.left = place.x;
        pencil.style.top = place.y;
        _pictures.Add(pencil);
    }

    /// <summary>A small photo with a dot: there is a lesson that the player has not looked at yet.</summary>
    private void AddPhoto(LessonInfo lesson, Vector2 place)
    {
        var photo = new VisualElement();
        photo.AddToClassList("story__photo");
        photo.style.left = place.x;
        photo.style.top = place.y;
        photo.AddPhoto("story__photo-picture", lesson);
        var dot = new VisualElement();
        dot.AddToClassList("story__photo-dot");
        photo.Add(dot);
        _pictures.Add(photo);
    }

    /// <summary>On one or two lines that are about as long. Beside the arrow the second one is as short as it can be.</summary>
    private void AddLines(string words, string style, int stop)
    {
        var text = Translation.Of(words);
        var lines = InLines(text, stop == StopAtArrow);
        for (var i = 0; i < lines.Length; i++)
            AddLabel(lines[i], style, PlaceOf(stop) + Vector2.up * (FirstLineTop + i * LineHeight));
    }

    private static string[] InLines(string text, bool isAtArrow)
    {
        var spaces = Enumerable.Range(0, text.Length).Where(i => text[i] == ' ').ToArray();
        if (text.Length <= LongestSingleLine || spaces.Length == 0)
            return new[] { text };

        var best = isAtArrow ? spaces[^1] : spaces.OrderBy(i => Mathf.Max(i, text.Length - i)).First();
        return new[] { text[..best], text[(best + 1)..] };
    }

    private void AddWords(string words, string style, Vector2 place) => AddLabel(Translation.Of(words), style, place);

    /// <param name="place">The middle of its top</param>
    private void AddLabel(string text, string style, Vector2 place)
    {
        var label = new Label(text);
        label.AddToClassList("story__words");
        label.AddToClassList(style);
        label.style.left = place.x;
        label.style.top = place.y;
        _words.Add(label);
    }

    // --- The route ---

    /// <summary>From the stop before it.</summary>
    private void DrawLine(int stop, bool isLater)
    {
        var from = PlaceOf(stop - 1);
        var to = PlaceOf(stop);
        if (from.y != to.y)
        {
            // Around the end of the paper
            var turn = Vector2.right * 37;
            var room = Vector2.right * RoomAroundPicture;
            DrawDots(from + room, from + turn + Vector2.up * 4, to + turn + Vector2.down * 4, to + room, isLater);
            return;
        }

        var side = Vector2.right * (Mathf.Sign(to.x - from.x) * RoomAroundPicture);
        var start = from + side;
        var end = to - side;
        DrawDots(start, Vector2.Lerp(start, end, .33f) + Vector2.down * Bow, Vector2.Lerp(start, end, .67f) + Vector2.down * Bow, end, isLater);
    }

    private void DrawWayHome()
    {
        var room = Vector2.left * RoomAroundPicture;
        var from = PlaceOf(_info.Friends.Length - 1) + room;
        var to = PlaceOf(0) + room;
        DrawDots(from, new Vector2(4, from.y - 4), new Vector2(4, to.y + 4), to, false);
    }

    /// <summary>Along a curve, all as far from each other.</summary>
    private void DrawDots(Vector2 start, Vector2 startPull, Vector2 endPull, Vector2 end, bool isLater)
    {
        var points = Enumerable.Range(0, Steps + 1).Select(step => PointAt((float)step / Steps)).ToArray();
        var length = Enumerable.Range(1, Steps).Sum(i => Vector2.Distance(points[i - 1], points[i]));
        var distance = length / Mathf.RoundToInt(length / DotDistance);
        var left = 0f;
        for (var i = 1; i <= Steps; i++)
        {
            var step = Vector2.Distance(points[i - 1], points[i]);
            for (; left <= step + .001f; left += distance)
                _route.AddCircle(isLater ? "story__dot" : "story__dot--travelled", Vector2.Lerp(points[i - 1], points[i], left / step), DotRadius);
            left -= step;
        }

        Vector2 PointAt(float time)
        {
            var rest = 1 - time;
            return rest * rest * rest * start + 3 * rest * rest * time * startPull + 3 * rest * time * time * endPull + time * time * time * end;
        }
    }
}
