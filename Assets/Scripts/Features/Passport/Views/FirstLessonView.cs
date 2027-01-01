using System.Collections;
using UnityEngine;

/// <summary>
/// After the first trip with a lesson the guide shows the player that there are lessons: he hangs a photo in the passport, and asks
/// them to press it. When they don't, he does it himself, so everybody has seen one. After the lesson he shows where it stays.
/// </summary>
public class FirstLessonView : MonoBehaviour
{
    /// <summary>In seconds, after the question.</summary>
    private const float Patience = 8;
    /// <summary>To see that the photo hangs there, before he asks something.</summary>
    private const float Breath = .35f;

    [SerializeField]
    private PassportPagesView _pages;

    [SerializeField]
    private PassportStampView _stamp;

    [SerializeField, Tooltip("When the photo comes")]
    private DialogItem _giftDialog;

    [SerializeField, Tooltip("He asks the player to press it")]
    private DialogItem _askDialog;

    [SerializeField, Tooltip("After the lesson")]
    private DialogItem _keepDialog;

    private BotController _botController;
    private BotModel _botModel;
    private DialogController _dialogController;
    private Coroutine _routine;
    private bool _isCarried;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _dialogController = App.Get<DialogController>();
    }

    /// <summary>The stamp is dry.</summary>
    public void Offer()
    {
        Stop();
        _routine = StartCoroutine(BringPhoto());
    }

    private IEnumerator BringPhoto()
    {
        // He has two hands, but needs both of them for the stamp
        yield return new WaitWhile(() => _stamp.IsBusy);

        _isCarried = true;
        var photo = _pages.Photo;
        _botController.Bring(photo.Handle, BotHand.Left);
        _dialogController.Talk(_giftDialog);
        yield return _pages.HangPhoto(_botModel.Backpack.position);
        LetGo();
        yield return new WaitWhile(() => _dialogController.IsTalking);
        yield return new WaitForSeconds(Breath);

        _dialogController.Talk(_askDialog);
        _botController.PointAt(photo.Sign, _askDialog.Duration + Patience);
        _pages.AskForLesson();
        yield return new WaitWhile(() => _dialogController.IsTalking);
        yield return new WaitForSeconds(Patience);
        _routine = null;
        _pages.OpenLesson();
    }

    /// <summary>The player is back from the lesson.</summary>
    public void ShowWhereItStays()
    {
        Stop();
        _dialogController.Talk(_keepDialog);
        _botController.PointAt(_pages.Photo.Card, _keepDialog.Duration);
    }

    public void Stop()
    {
        if (_routine != null)
            StopCoroutine(_routine);
        _routine = null;
        LetGo();
    }

    private void LetGo()
    {
        if (_isCarried)
            _botController.PutAway(_pages.Photo.Handle);
        _isCarried = false;
    }
}
