using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The dust and the gas that the planets are born from, with the glow and the tails of the planets in it. The dust is one mesh
/// that is drawn at once: StarDust.shader knows where each speck is. This only passes on what PlanetBirthView wants to see.
/// The dust makes room for the hands of the player.
/// </summary>
public class StarDustView : MonoBehaviour
{
    private const int Planets = 8;
    private const int Specks = 14000;
    /// <summary>One in so many specks belongs to no planet, and is blown away in the end.</summary>
    private const float FreeDust = .14f;
    private const int TailParts = 40;
    /// <summary>In metres from the sun, more than any speck gets away from it. Unity doesn't draw what it thinks is out of view.</summary>
    private const float Reach = 10;
    // The disk of gas. Close to each other, or the dark rings in it would have corners
    private const int GasRings = 72;
    private const int GasParts = 160;
    private const float GasStart = .3f;
    private const float GasEnd = 4.4f;
    /// <summary>The dust streams back slowly behind a hand.</summary>
    private const float HandSpeed = 9;
    private const float HandDuration = .4f;

    // The kinds of things in the mesh, as in the shader
    private const int Speck = 0;
    private const int Planet = 1;
    private const int Sun = 2;
    private const int Tail = 3;

    private static readonly InteractorHandedness[] Sides = { InteractorHandedness.Left, InteractorHandedness.Right };
    private static readonly int PlanetPlaces = Shader.PropertyToID("_Planets");
    private static readonly int Rings = Shader.PropertyToID("_Rings");
    private static readonly int Tilts = Shader.PropertyToID("_Tilts");
    private static readonly int Hands = Shader.PropertyToID("_Hands");
    private static readonly int Dust = Shader.PropertyToID("_Dust");
    private static readonly int Shine = Shader.PropertyToID("_Shine");
    private static readonly int Turned = Shader.PropertyToID("_Turned");

    [SerializeField]
    private MeshRenderer _specks;

    [SerializeField]
    private MeshRenderer _gas;

    private readonly Vector4[] _places = new Vector4[Planets];
    private readonly Vector4[] _rings = new Vector4[Planets];
    private readonly Vector4[] _tilts = new Vector4[Planets];
    private readonly Vector4[] _hands = new Vector4[2];
    private MaterialPropertyBlock _look;
    private PlayerRig _playerRig;

    private void Awake()
    {
        _look = new MaterialPropertyBlock();
        _playerRig = App.Get<PlayerRig>();
        Hide();
    }

    private void OnDestroy()
    {
        Destroy(_specks.GetComponent<MeshFilter>().sharedMesh);
        Destroy(_gas.GetComponent<MeshFilter>().sharedMesh);
    }

    /// <summary>This takes a moment, so it is done before the player waits for it.</summary>
    /// <param name="orbits">The planets, from the sun</param>
    public void Prepare(IReadOnlyList<PlanetOrbit> orbits)
    {
        _specks.GetComponent<MeshFilter>().sharedMesh = MakeDust(orbits);
        _gas.GetComponent<MeshFilter>().sharedMesh = MakeGas();
    }

    public void Hide() => _specks.enabled = _gas.enabled = false;

    /// <param name="dust">How far it has fallen together, how much of it can be seen, how far it has been cleaned up into
    /// rings, and how far the rest is blown away. All from 0 to 1</param>
    /// <param name="shine">How far the light is from the sun and how bright, and how large the flash of the sun is and how
    /// bright</param>
    /// <param name="turned">How far the dust at a metre from the sun has turned, in radians</param>
    public void Show(IReadOnlyList<PlanetOrbit> orbits, Vector4 dust, Vector4 shine, float turned)
    {
        for (var i = 0; i < Planets; i++)
        {
            _places[i] = orbits[i].ForDust;
            _rings[i] = orbits[i].RingForDust;
            _tilts[i] = orbits[i].TiltForDust;
        }

        for (var i = 0; i < Sides.Length; i++)
            FollowHand(i);

        _look.SetVectorArray(PlanetPlaces, _places);
        _look.SetVectorArray(Rings, _rings);
        _look.SetVectorArray(Tilts, _tilts);
        _look.SetVectorArray(Hands, _hands);
        _look.SetVector(Dust, dust);
        _look.SetVector(Shine, shine);
        _look.SetFloat(Turned, turned);
        _specks.SetPropertyBlock(_look);
        _gas.SetPropertyBlock(_look);
        _specks.enabled = _gas.enabled = true;
    }

    /// <summary>The last number is how much the dust notices this hand, from 0 to 1.</summary>
    private void FollowHand(int side)
    {
        var pointer = _playerRig.PointerOf(Sides[side]);
        var hand = _hands[side];
        var strength = Mathf.MoveTowards(hand.w, pointer != null ? 1 : 0, Time.deltaTime / HandDuration);
        if (pointer != null)
        {
            var place = pointer.HandOrigin().position;
            hand = hand.w > 0 ? Vector3.Lerp(hand, place, Smoothing.Step(HandSpeed)) : place;
        }

        hand.w = strength;
        _hands[side] = hand;
    }

    // --- The meshes ---

    private static Mesh MakeDust(IReadOnlyList<PlanetOrbit> orbits)
    {
        var vertices = new List<Vector3>();
        var which = new List<Vector3>();
        var triangles = new List<int>();
        for (var i = 0; i < Specks; i++)
            AddSquare(Speck, (i + 1) / (float)Specks, PlanetOf(i / (float)Specks, orbits));
        AddSquare(Sun, 0, 0);
        for (var i = 0; i < Planets; i++)
        {
            AddSquare(Planet, orbits[i].PlanetRadius, i);
            AddTail(i);
        }

        var mesh = new Mesh { name = "Star Dust" };
        mesh.SetVertices(vertices);
        mesh.SetUVs(0, which);
        return Finish(mesh, triangles);

        void AddSquare(int kind, float number, int planet)
        {
            AddPair(kind, number, planet, -1, 0);
            AddPair(kind, number, planet, 1, 0);
            Connect();
        }

        void AddTail(int planet)
        {
            for (var part = 0; part <= TailParts; part++)
            {
                AddPair(Tail, 0, planet, 0, part / (float)TailParts);
                if (part > 0)
                    Connect();
            }
        }

        void AddPair(int kind, float number, int planet, float up, float along)
        {
            for (var side = -1; side <= 1; side += 2)
            {
                vertices.Add(new Vector3(side, up, kind));
                which.Add(new Vector3(number, planet, along));
            }
        }

        // The last pair with the one before
        void Connect()
        {
            var last = vertices.Count - 1;
            triangles.AddRange(new[] { last - 3, last - 1, last - 2, last - 2, last - 1, last });
        }
    }

    /// <summary>A flat disk. Each point has its angle around the sun, and how far away it is.</summary>
    private static Mesh MakeGas()
    {
        var vertices = new List<Vector3>();
        var triangles = new List<int>();
        for (var ring = 0; ring <= GasRings; ring++)
        {
            for (var part = 0; part <= GasParts; part++)
            {
                var radius = Mathf.Lerp(GasStart, GasEnd, ring / (float)GasRings);
                vertices.Add(new Vector3(2 * Mathf.PI * part / GasParts, radius));
                if (ring == 0 || part == 0)
                    continue;

                var last = vertices.Count - 1;
                var closer = last - GasParts - 1;
                triangles.AddRange(new[] { closer - 1, last - 1, closer, closer, last - 1, last });
            }
        }

        var mesh = new Mesh { name = "Star Gas" };
        mesh.SetVertices(vertices);
        return Finish(mesh, triangles);
    }

    private static Mesh Finish(Mesh mesh, List<int> triangles)
    {
        mesh.SetTriangles(triangles, 0);
        mesh.bounds = new Bounds(Vector3.zero, Vector3.one * Reach * 2);
        mesh.UploadMeshData(true);
        return mesh;
    }

    /// <summary>A long orbit gets more dust than a short one. Returns a number after the last planet for dust that is free.</summary>
    private static int PlanetOf(float share, IReadOnlyList<PlanetOrbit> orbits)
    {
        var total = 0f;
        foreach (var orbit in orbits)
            total += orbit.Radius;

        var left = share / (1 - FreeDust) * total;
        for (var i = 0; i < orbits.Count; i++)
        {
            left -= orbits[i].Radius;
            if (left < 0)
                return i;
        }

        return Planets;
    }
}
