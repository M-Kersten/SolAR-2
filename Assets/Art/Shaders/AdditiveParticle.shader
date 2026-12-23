// URP's unlit particle, additive, but it never writes alpha. With passthrough, alpha decides how much of the
// room is visible, and URP's own additive mode always adds to it, which darkens the room around the particles.
Shader "SolAR/Additive Particle"
{
    Properties
    {
        [MainTexture] _BaseMap("Base Map", 2D) = "white" {}
        [MainColor] _BaseColor("Base Color", Color) = (1,1,1,1)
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

            Blend SrcAlpha One
            ColorMask RGB
            ZWrite Off
            Cull Back

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex vertParticleUnlit
            #pragma fragment fragParticleUnlit

            #define _SURFACE_TYPE_TRANSPARENT 1
            #pragma shader_feature_local_fragment _ _COLOROVERLAY_ON

            #pragma multi_compile_instancing
            #pragma instancing_options procedural:ParticleInstancingSetup
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/Shaders/Particles/ParticlesUnlitInput.hlsl"
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/Shaders/Particles/ParticlesUnlitForwardPass.hlsl"
            ENDHLSL
        }
    }
}
