using DG.Tweening;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

[RequireComponent(typeof(Animator), typeof(XRSimpleInteractable))]
public class TutorialBotView : MonoBehaviour
{
    private const float EnterDuration = 1.5f;
    private const float StepDuration = .5f;
    private const float LeaveDuration = 1;
    private const float TurnSpeed = 12;

    private PlayerRig _playerRig;
    private TutorialController _tutorialController;
    private TutorialModel _tutorialModel;
    private Animator _animator;

    private Vector3 _velocity;
    private Vector3 _previousPosition;
    private Vector3 _originalPosition;
    private Vector3 _originalScale;

    private static readonly int MotionX = Animator.StringToHash("Motion_X");
    private static readonly int MotionY = Animator.StringToHash("Motion_Y");

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _tutorialController = App.Get<TutorialController>();
        _tutorialModel = App.Get<TutorialModel>();
        _tutorialModel.OnTutorialStart += Enter;
        _tutorialModel.OnNextTutorialStep += ShowStep;
        _tutorialModel.OnAllStepsCompleted += Leave;

        _animator = GetComponent<Animator>();
        GetComponent<XRSimpleInteractable>().selectEntered.AddListener(_ => _tutorialController.NextTutorialStep());

        _originalPosition = transform.position;
        _originalScale = transform.localScale;
        gameObject.SetActive(false);
    }

    private void OnDestroy()
    {
        _tutorialModel.OnTutorialStart -= Enter;
        _tutorialModel.OnNextTutorialStep -= ShowStep;
        _tutorialModel.OnAllStepsCompleted -= Leave;
    }

    private void Update()
    {
        var newVelocity = transform.InverseTransformDirection(transform.position - _previousPosition) / Time.deltaTime;
        _velocity = Vector3.Lerp(_velocity, newVelocity, Time.deltaTime * 5);
        if (_velocity.magnitude < .01f)
            _velocity = Vector3.zero;

        var lookRotation = Quaternion.LookRotation(_playerRig.Camera.transform.position - transform.position);
        transform.rotation = Quaternion.Slerp(transform.rotation, lookRotation, Smoothing.Step(TurnSpeed));

        _previousPosition = transform.position;
        _animator.SetFloat(MotionX, _velocity.x * .2f);
        _animator.SetFloat(MotionY, _velocity.z * .2f);
    }

    private void Enter()
    {
        transform.DOKill();
        gameObject.SetActive(true);
        transform.localScale = _originalScale;
        transform.position = _originalPosition + Vector3.right * 3;
        _previousPosition = transform.position;
        ShowStep(EnterDuration);
    }

    private void ShowStep() => ShowStep(StepDuration);

    private void ShowStep(float duration)
    {
        var step = _tutorialModel.CurrentTutorial;
        transform.DOKill();
        transform.DOMove(_originalPosition + step.MoveLocation, duration)
            .SetEase(Ease.OutBack)
            .OnComplete(() => _animator.SetTrigger(step.AnimationId()))
            .SetLink(gameObject);
    }

    private void Leave()
    {
        transform.DOKill();
        transform.DOMoveY(transform.position.y + 3, LeaveDuration).SetEase(Ease.OutBack).SetLink(gameObject);
        transform.DOScale(Vector3.zero, LeaveDuration)
            .SetEase(Ease.InOutSine)
            .OnComplete(() =>
            {
                _tutorialController.EndTutorial();
                gameObject.SetActive(false);
            })
            .SetLink(gameObject);
    }
}
