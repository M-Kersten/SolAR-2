using System.Collections;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// The lesson of a trip, one slide at a time. The keys below it go to another slide, or back to the passport. The guide also tells
/// what every slide says.
/// </summary>
public class LessonScreenView : RolledScreenView
{
    // In seconds
    private const float DarkenDuration = .14f;
    private const float BrightenDuration = .26f;

    private static readonly int Bright = Shader.PropertyToID("_Bright");

    [SerializeField]
    private MachineKey _doneKey;

    [SerializeField]
    private MachineKey _backKey;

    [SerializeField]
    private MachineKey _nextKey;

    [SerializeField, Tooltip("What the guide says about the screen, the first time")]
    private DialogItem _firstTimeDialog;

    [SerializeField]
    private AudioClip _slideSound;

    private AudioSource _audioSource;
    private Tween _fade;
    private Coroutine _turning;
    private float _brightness = 1;
    private LessonSlide[] _slides;
    private int _slide;

    private MenuController _menuController;
    private MenuModel _menuModel;
    private PassportModel _passportModel;

    protected override MenuScreen Menu => MenuScreen.Lesson;
    protected override MachineKey[] Keys => new[] { _doneKey, _backKey, _nextKey };
    private int LastSlide => _slides.Length - 1;

    protected override void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _menuController = App.Get<MenuController>();
        _menuModel = App.Get<MenuModel>();
        _passportModel = App.Get<PassportModel>();
        base.Awake();
    }

    protected override void Start()
    {
        _doneKey.OnPressed += _menuController.CloseLesson;
        _backKey.OnPressed += () => TurnTo(_slide - 1);
        _nextKey.OnPressed += () => TurnTo(_slide + 1);
        base.Start();
    }

    protected override void Interrupt()
    {
        base.Interrupt();
        Stop(_turning);
    }

    protected override void Prepare()
    {
        _slides = _menuModel.Lesson.SlidesFor(_passportModel.Audience);
        _slide = 0;
        Prints.Print(_slides, _slide);
        Shine(1);
        ShowKeys();
    }

    protected override void OnUnroll()
    {
        if (_passportModel.IsFirstLesson)
            Say(_firstTimeDialog);
    }

    protected override IEnumerator Tell()
    {
        TellSlide();
        yield break;
    }

    private void TellSlide() => Tell(_slides[_slide].Voice);

    private void TurnTo(int slide)
    {
        // The keys only change after the slide does, so a quick second press can come too late
        if (slide < 0 || slide > LastSlide)
            return;

        _slide = slide;
        StopTelling();
        FallSilent();
        Push();
        _audioSource.PlayOneShot(_slideSound);
        Stop(_turning);
        _turning = StartCoroutine(Turn());
    }

    /// <summary>The screen gets dark for a moment, like between two slides of an old projector.</summary>
    private IEnumerator Turn()
    {
        yield return Fade(0, DarkenDuration);
        Prints.Print(_slides, _slide);
        yield return new WaitWhile(() => Prints.IsPrinting);
        yield return Fade(1, BrightenDuration);
        ShowKeys();
        TellSlide();
    }

    private YieldInstruction Fade(float brightness, float duration)
    {
        // A player who presses quickly already wants another slide while this one still gets bright
        _fade.Kill();
        _fade = DOVirtual.Float(_brightness, brightness, duration, Shine).SetTarget(transform).SetLink(gameObject);
        return _fade.WaitForCompletion();
    }

    private void Shine(float brightness)
    {
        _brightness = brightness;
        Paper.material.SetFloat(Bright, brightness);
    }

    /// <summary>A key with nowhere to go is worn out.</summary>
    private void ShowKeys()
    {
        _doneKey.Prepare(true);
        _backKey.Prepare(_slide > 0);
        _nextKey.Prepare(_slide < LastSlide);
    }
}
