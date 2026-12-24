using System.Collections.Generic;
using System.Linq;

using UnityEngine;
using UnityEngine.EventSystems;

public static class UIService
{
    /// <summary>
    /// OnMouseDown also fires on objects that are covered by the UI, so check this before handling a tap in the world.
    /// World space canvases are ignored, since those are part of the world themselves.
    /// </summary>
    public static bool IsPointerOverScreenUI()
    {
        var eventSystem = EventSystem.current;
        if (eventSystem == null)
            return false;

        var results = new List<RaycastResult>();
        eventSystem.RaycastAll(new PointerEventData(eventSystem) { position = Input.mousePosition }, results);
        return results.Any(result => result.module.TryGetComponent(out Canvas canvas) && canvas.renderMode != RenderMode.WorldSpace);
    }
}
