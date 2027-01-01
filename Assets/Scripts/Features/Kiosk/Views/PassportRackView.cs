using UnityEngine;

/// <summary>
/// The passports on the counter of the kiosk. Each of them is a journey that is saved: the player goes on with one of them, or
/// takes an empty one to start from the beginning. In the demo nothing is saved, so there lies only one, to look at.
/// </summary>
public class PassportRackView : MonoBehaviour
{
    [SerializeField, Tooltip("In the order of their numbers")]
    private CounterPassportView[] _passports;

    [SerializeField]
    private GameObject[] _demoPassport;

    private PassportModel _passportModel;

    private void Awake()
    {
        _passportModel = App.Get<PassportModel>();
        var passportController = App.Get<PassportController>();
        for (var i = 0; i < _passports.Length; i++)
        {
            var number = i + 1;
            _passports[i].OnPressed += () => passportController.Take(number);
        }

        _passportModel.OnTaken += Show;
    }

    /// <summary>Not in Awake: when this goes away before the passports are awake, they never get their buttons.</summary>
    private void Start()
    {
        gameObject.SetActive(!Edition.IsDemo);
        foreach (var part in _demoPassport)
            part.SetActive(Edition.IsDemo);
    }

    private void OnDestroy()
    {
        _passportModel.OnTaken -= Show;
    }

    /// <summary>The player comes to the kiosk, and maybe they got answers since the last time.</summary>
    public void Prepare()
    {
        Show();
        foreach (var passport in _passports)
            passport.Rest();
    }

    public void SetEnabled(bool isEnabled)
    {
        foreach (var passport in _passports)
            passport.SetEnabled(isEnabled);
    }

    private void Show()
    {
        for (var i = 0; i < _passports.Length; i++)
            _passports[i].Show(_passportModel.Number == i + 1, _passportModel.CountAnswers(i + 1));
    }
}
