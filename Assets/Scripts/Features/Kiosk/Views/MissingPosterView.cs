using UnityEngine;

/// <summary>
/// The one planet that nobody ever made a poster of. The player makes it on their trip, and from then on it hangs in the kiosk.
/// </summary>
public class MissingPosterView : MonoBehaviour
{
    [SerializeField]
    private PlanetName _planet;

    [SerializeField, Tooltip("With a question mark")]
    private GameObject _missing;

    [SerializeField, Tooltip("With the photo that the player took there")]
    private GameObject _made;

    private PassportModel _passportModel;

    private void Awake()
    {
        _passportModel = App.Get<PassportModel>();
        _passportModel.OnTaken += Show;
    }

    private void OnDestroy() => _passportModel.OnTaken -= Show;

    /// <summary>The player is back at the kiosk.</summary>
    private void OnEnable() => Show();

    private void Show()
    {
        var isMade = _passportModel.HasAnswer(_planet);
        _missing.SetActive(!isMade);
        _made.SetActive(isMade);
    }
}
