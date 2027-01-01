#ifndef SOLAR_SKETCH_INCLUDED
#define SOLAR_SKETCH_INCLUDED

// What the lines and the soft shapes of a drawing in the air have in common

#include "ModelSun.hlsl"
#include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"

CBUFFER_START(UnityPerMaterial)
    half4 _Ink;
    half4 _Outline;
    half _InkStrength;
    float _EdgeWidth;
    float _OutlineWidth;
    float _Step;
    float _StepTime;
    float _Clock;
    half _Strength;
CBUFFER_END

/// In seconds, for what doesn't belong to this step any more
static const float SketchFade = .35;

/// From 0 to 1: whether it is there now
/// @param steps The first and the last step. When something goes away in the middle of the last one, the part behind the comma says
/// when: in hundreds of seconds
float ShownOf(float2 steps)
{
    float last = floor(steps.y + .0005);
    float leavesAt = (steps.y - last) * 100;
    if (leavesAt < .05)
    {
        last += 1;
        leavesAt = 0;
    }

    if (_Step < steps.x - .5 || _Step > last + .5)
        return 0;
    return _Step > last - .5 ? saturate(1 - (_StepTime - leavesAt) / SketchFade) : 1;
}

/// From 0 to 1: how much of it is there already
float DrawnOf(float4 times)
{
    return _Step > times.z + .5 ? 1 : saturate((_StepTime - times.x) / max(times.y, 1e-3));
}

#endif
