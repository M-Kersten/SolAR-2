// URP's unlit particle, additive, but it never writes alpha. With passthrough, alpha decides how much of the
// room is visible, and URP's own additive mode always adds to it, which darkens the room around the particles.
Shader "SolAR/Additive Particle"
{
    Properties
    {
        [MainTexture] _BaseMap("Base Map", 2D) = "white" {}
        [MainColor] _BaseColor("Base Color", Color) = (1,1,1,1)
        _Cover("How much it hides what is behind it", Range(0, 1)) = 0
        [HideInInspector] _EmissionColor("Emission", Color) = (0,0,0)
        [HideInInspector] _BaseColorAddSubDiff("Color Mode", Vector) = (0,0,0,0)
        [HideInInspector] _SoftParticleFadeParams("Soft Particles", Vector) = (0,0,0,0)
        [HideInInspector] _CameraFadeParams("Camera Fade", Vector) = (0,0,0,0)
        [HideInInspector] _Cutoff("Alpha Cutoff", Range(0.0, 1.0)) = 0.5
        [HideInInspector] _DistortionStrengthScaled("Distortion Strength", Float) = 0.1
        [HideInInspector] _DistortionBlend("Distortion Blend", Range(0.0, 1.0)) = 0.5
    }

    SubShader
    {
        Tags
        {
            "RenderType" = "Transparent"
            "Queue" = "Transparent"
            "IgnoreProjector" = "True"
            "PreviewType" = "Plane"
            "RenderPipeline" = "UniversalPipeline"
        }

        Pass
        {
            Name "ForwardLit"

            // With a cover of 0 it only adds light. In front of a bright cloud nobody would see that
            Blend One OneMinusSrcAlpha
            ColorMask RGB
            ZWrite Off
            Cull Back

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex vertParticleUnlit
            #pragma fragment Flame

            #define _SURFACE_TYPE_TRANSPARENT 1
            #pragma shader_feature_local_fragment _ _COLOROVERLAY_ON

            #pragma multi_compile_instancing
            #pragma instancing_options procedural:ParticleInstancingSetup
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/Shaders/Particles/ParticlesUnlitInput.hlsl"
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/Shaders/Particles/ParticlesUnlitForwardPass.hlsl"

            half _Cover;

            half4 Flame(VaryingsParticle input) : SV_Target
            {
                half4 color = fragParticleUnlit(input);
                // The pictures of light have black corners and no alpha, so where it is dark there is nothing to hide something
                half shape = saturate(max(color.r, max(color.g, color.b)) * 1.2h);
                return half4(color.rgb * color.a, color.a * shape * _Cover);
            }
            ENDHLSL
        }
    }
}
