using System.Linq;
using UnityEngine;

/// <summary>
/// The flame under the robot: long when it works hard, and small when it only hangs in the air. In the cold it leaves
/// little white clouds behind, in space it spreads out and is hard to see, and under water there are only bubbles.
/// </summary>
public class RobotFlame
{
    private static readonly int FlameLight = Shader.PropertyToID("_RobotFlame");
    private static readonly int BaseColor = Shader.PropertyToID("_BaseColor");
    private static readonly int Cover = Shader.PropertyToID("_Cover");
    private static readonly int PuffColor = Shader.PropertyToID("_Color");
    private static readonly int PlaceShare = Shader.PropertyToID("_PlaceShare");
    private static readonly int PlaceRed = Shader.PropertyToID("_PlaceRed");
    private static readonly int PlaceGreen = Shader.PropertyToID("_PlaceGreen");
    private static readonly int PlaceBlue = Shader.PropertyToID("_PlaceBlue");

    private const string BubblesName = "Bubbles";
    private const string PuffsName = "Puffs";

    /// <summary>How much longer the flame gets, and how many more sparks there are.</summary>
    private const float Longer = .9f;
    private const float MoreSparks = 3;
    private const float FlareSpeed = 10;
    // The light that it throws on the robot, and how much that flickers
    private const float Brightness = .8f;
    private const float Flicker = .22f;
    private const float FlickerSpeed = 5;

    // What the particles are: the blue heart of the flame lives very short, and there are only a few sparks. In seconds, and per second
    private const float ShortLife = .2f;
    private const float FewSparks = 15;
    /// <summary>Bubbles per second when it hangs still, and how many more when it flies.</summary>
    private const float Bubbling = 9;
    private const float MoreBubbles = 16;

    /// <summary>In a fast flight it leaves this part less puffs behind, or they would be a rope across the view.</summary>
    private const float FewerPuffs = .35f;
    /// <summary>A puff is lit from all sides. White is this much times the light of the place, and never quite black.</summary>
    private const float PuffLight = 2.2f;
    private const float DarkestPuff = .05f;
    private const float BrightestPuff = .8f;

    private static readonly Look InAir = new(Color.white, .55f, 1, 1, 3.5f, .45f, .3f);
    private static readonly Look InTheCold = new(Color.white, .6f, 1.1f, .9f, 8, .7f, .6f);
    private static readonly Look InVacuum = new(new Color(.5f, .55f, .62f), .1f, 1.7f, 1.7f, 0, 0, 0);

    private readonly Transform _thruster;
    private readonly Part[] _parts;
    private readonly ParticleSystem _bubbles;
    /// <summary>Little clouds that stay behind in the world.</summary>
    private readonly ParticleSystem _puffs;
    private readonly ParticleSystemRenderer _puffsRenderer;
    private readonly MaterialPropertyBlock _puffLook = new();
    private Look _look = InAir;
    private Surroundings? _surroundings;
    private float _strength;

    public RobotFlame(GameObject thruster)
    {
        _thruster = thruster.transform;
        var particles = thruster.GetComponentsInChildren<ParticleSystem>(true);
        _bubbles = particles.FirstOrDefault(part => part.name == BubblesName);
        _puffs = particles.FirstOrDefault(part => part.name == PuffsName);
        if (_puffs != null)
            _puffsRenderer = _puffs.GetComponent<ParticleSystemRenderer>();
        _parts = particles.Where(part => part != _bubbles && part != _puffs).Select(part => new Part(part)).ToArray();
        // The flame flies along with the robot. Its sparks stay behind in the world
        foreach (var part in _parts.Where(part => part.IsSpark))
        {
            var main = part.Particles.main;
            main.simulationSpace = ParticleSystemSimulationSpace.World;
        }
    }

    /// <summary>The robot is suddenly somewhere else, and its old puffs did not come along.</summary>
    public void Jump()
    {
        foreach (var part in _parts)
            part.Particles.Clear();
        if (_puffs != null)
            _puffs.Clear();
        if (_bubbles != null)
            _bubbles.Clear();
    }

    /// <param name="effort">From 0 to 1</param>
    /// <param name="isOff">What was burning already goes on until it is gone</param>
    public void Burn(float effort, Surroundings surroundings, bool isOff)
    {
        _strength = Mathf.Lerp(_strength, effort, Smoothing.Step(FlareSpeed));
        if (_surroundings != surroundings)
            Enter(surroundings);

        var isInWater = surroundings == Surroundings.Water;
        foreach (var part in _parts)
        {
            var main = part.Particles.main;
            main.startLifetimeMultiplier = part.Lifetime * (1 + Longer * _strength);
            var emission = part.Particles.emission;
            emission.rateOverTimeMultiplier = isOff ? 0 : part.Rate * (1 + (part.IsSpark ? MoreSparks * _strength : 0));
        }

        if (_puffs != null && _look.Puffs > 0)
        {
            var emission = _puffs.emission;
            // Around the kiosk and the solar system is the room of the player, and there it leaves nothing behind
            var isInPlace = Shader.GetGlobalFloat(PlaceShare) > 0;
            emission.rateOverTimeMultiplier = isInPlace && !isOff ? _look.Puffs * (1 - FewerPuffs * _strength) : 0;
            _puffLook.SetColor(PuffColor, ColorOfPuffs());
            _puffsRenderer.SetPropertyBlock(_puffLook);
        }

        if (isInWater && _bubbles != null)
        {
            var emission = _bubbles.emission;
            emission.rateOverTimeMultiplier = isOff ? 0 : Bubbling + MoreBubbles * _strength;
        }

        var light = _thruster.gameObject.activeInHierarchy && !isInWater && !isOff ? Brightness * (1 + _strength) : 0;
        light *= 1 + Flicker * (Mathf.PerlinNoise1D(Time.time * FlickerSpeed) - .5f);
        var place = _thruster.position;
        Shader.SetGlobalVector(FlameLight, new Vector4(place.x, place.y, place.z, light));
    }

    private Color ColorOfPuffs()
    {
        var linear = new Color(LightFrom(PlaceRed), LightFrom(PlaceGreen), LightFrom(PlaceBlue));
        var color = linear.gamma;
        color.a = _look.PuffCover;
        return color;
    }

    private static float LightFrom(int color) => Mathf.Clamp(Shader.GetGlobalVector(color).w * PuffLight, DarkestPuff, BrightestPuff);

    private void Enter(Surroundings surroundings)
    {
        _surroundings = surroundings;
        var isInWater = surroundings == Surroundings.Water;
        _look = surroundings switch
        {
            Surroundings.Cold => InTheCold,
            Surroundings.Vacuum => InVacuum,
            _ => InAir
        };
        foreach (var part in _parts)
            part.Show(_look, !isInWater);

        if (_bubbles != null)
            _bubbles.gameObject.SetActive(isInWater);
        if (_puffs == null)
            return;

        var hasPuffs = !isInWater && _look.Puffs > 0;
        _puffs.gameObject.SetActive(hasPuffs);
        var main = _puffs.main;
        main.startLifetimeMultiplier = _look.PuffLife;
    }

    /// <summary>In one kind of air.</summary>
    private readonly struct Look
    {
        public readonly Color Tint;
        /// <summary>How much it hides what is behind it, from 0 to 1. Without that nobody sees light in front of a white cloud.</summary>
        public readonly float Cover;
        /// <summary>How many times larger and faster the white part of the flame is.</summary>
        public readonly float Larger;
        public readonly float Faster;
        /// <summary>Per second, when it hangs still. How long they stay, in seconds, and how much they hide.</summary>
        public readonly float Puffs;
        public readonly float PuffLife;
        public readonly float PuffCover;

        public Look(Color tint, float cover, float larger, float faster, float puffs, float puffLife, float puffCover)
        {
            Tint = tint;
            Cover = cover;
            Larger = larger;
            Faster = faster;
            Puffs = puffs;
            PuffLife = puffLife;
            PuffCover = puffCover;
        }
    }

    /// <summary>One of the particle systems of the flame, and how that was made.</summary>
    private class Part
    {
        public readonly ParticleSystem Particles;
        public readonly bool IsSpark;
        private readonly bool _isWhite;
        private readonly ParticleSystemRenderer _renderer;
        private readonly Color _color;
        private readonly float _size;
        private readonly float _speed;

        public Part(ParticleSystem particles)
        {
            Particles = particles;
            _renderer = particles.GetComponent<ParticleSystemRenderer>();
            _color = _renderer.sharedMaterial.GetColor(BaseColor);
            var main = particles.main;
            Lifetime = main.startLifetimeMultiplier;
            Rate = particles.emission.rateOverTimeMultiplier;
            _size = main.startSizeMultiplier;
            _speed = main.startSpeedMultiplier;
            IsSpark = Rate < FewSparks;
            _isWhite = !IsSpark && Lifetime > ShortLife;
        }

        /// <summary>In seconds, and in particles per second.</summary>
        public float Lifetime { get; }
        public float Rate { get; }

        public void Show(Look look, bool isVisible)
        {
            _renderer.enabled = isVisible;
            var block = new MaterialPropertyBlock();
            block.SetColor(BaseColor, _color * look.Tint);
            block.SetFloat(Cover, look.Cover);
            _renderer.SetPropertyBlock(block);
            if (!_isWhite)
                return;

            var main = Particles.main;
            main.startSizeMultiplier = _size * look.Larger;
            main.startSpeedMultiplier = _speed * look.Faster;
        }
    }
}
