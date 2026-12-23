using UnityEngine;
using UnityEngine.UI;

[RequireComponent(typeof(Button))]
public class PlaceSolarButton : MonoBehaviour
{
    private void Awake()
    {
        GetComponent<Button>().onClick.AddListener(App.Get<SolarPlacementController>().Place);
    }
}
