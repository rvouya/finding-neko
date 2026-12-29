using UnityEngine; using UnityEngine.InputSystem;
/// Gerak pemain dan kamera. WASD jalan, Shift lari, Ctrl mengendap, Spasi lompat, V ganti sudut pandang.
[RequireComponent(typeof(CharacterController))]
public class Pemain : MonoBehaviour {
    public Animator anim; public Transform kamera, kepala; public Renderer[] tubuh;
    public float jalan = 2f, lari = 4.4f, endap = .7f, sensitivitas = .12f, jarakKamera = 2.6f, tinggiMata = 1.2f, dorongLompat = 4.4f; public ParticleSystem debu;
   
    public bool OrangPertama { get; private set; }
    public float Laju { get; private set; }
    public bool BisaGerak = true; public bool Sibuk => sibuk > 0 || Melompat; public bool Melompat { get; private set; }
    const float KlipJalan = 1.04f, KlipLari = 2.66f, LamaDarat = .24f;   // laju asli animasi Walking dan Running (m/detik), supaya kaki tidak selip
    CharacterController cc; Transform kakiKiri, kakiKanan; Vector3 maju; float yaw, pitch = 12, jatuh, sibuk, jarakKini, pov, langkahLalu, udara, mendarat, siap, lompatLari; Lompatan lompatan; bool kiriDiBawah; string klip;
    void Awake() { cc = GetComponent<CharacterController>(); lompatan = new Lompatan(transform, anim.transform); yaw = transform.eulerAngles.y; jarakKini = jarakKamera; foreach (var t in anim.GetComponentsInChildren<Transform>()) { if (t.name.EndsWith("LeftFoot")) kakiKiri = t; if (t.name.EndsWith("RightFoot")) kakiKanan = t; } }
    void Update() {
        var k = Keyboard.current; var arah = Vector2.zero;
        sibuk -= Time.deltaTime; var bebas = BisaGerak && sibuk <= 0;
        if (BisaGerak && k != null) {
            if (bebas) arah = new Vector2((k.dKey.isPressed ? 1 : 0) - (k.aKey.isPressed ? 1 : 0), (k.wKey.isPressed ? 1 : 0) - (k.sKey.isPressed ? 1 : 0));
            if (k.vKey.wasPressedThisFrame) GantiPandangan();
            var m = (Mouse.current?.delta.ReadValue() ?? Vector2.zero) * sensitivitas; yaw += m.x; pitch = Mathf.Clamp(pitch - m.y, OrangPertama ? -70 : -15, 70);
        }
        var target = arah == Vector2.zero ? 0 : k.leftCtrlKey.isPressed ? endap : k.leftShiftKey.isPressed ? lari : jalan;
        Laju = Mathf.MoveTowards(Laju, target, 10 * Time.deltaTime);
        if (arah != Vector2.zero) maju = Quaternion.Euler(0, yaw, 0) * new Vector3(arah.x, 0, arah.y).normalized;   // arah terakhir disimpan supaya berhentinya melambat
        if (OrangPertama) transform.rotation = Quaternion.Euler(0, yaw, 0);
        else if (arah != Vector2.zero) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(maju), 10 * Time.deltaTime);
        // Lompat: jongkok sekejap, lepas landas, jatuh lebih cepat daripada naik supaya terasa berbobot. Spasi dilepas cepat = lompat pendek
        var darat = cc.isGrounded; udara = darat ? 0 : udara + Time.deltaTime; mendarat -= Time.deltaTime;
        if (Melompat && siap <= 0 && darat && jatuh <= 0) { Melompat = false; mendarat = LamaDarat; Suara.Main("langkah", .3f); debu.Play(); }
        jatuh = darat && jatuh <= 0 ? -1 : jatuh - (jatuh < 0 ? 19 : k != null && k.spaceKey.isPressed ? 13.5f : 26) * Time.deltaTime; if ((cc.collisionFlags & CollisionFlags.Above) != 0) jatuh = Mathf.Min(jatuh, 0);
        if (siap > 0 && (siap -= Time.deltaTime) <= 0) { jatuh = dorongLompat; Suara.Main("langkah", .15f); }
        if (bebas && !Melompat && udara < .12f && k != null && k.spaceKey.wasPressedThisFrame) { Melompat = true; siap = .09f; lompatLari = Mathf.InverseLerp(1.2f, 3.2f, Laju); Mainkan("Look_Around"); }
        cc.Move((maju * Laju + Vector3.up * jatuh) * Time.deltaTime);
        if (sibuk <= 0 && !Melompat) { var lariKah = Laju > 2.6f; Mainkan(lariKah ? "Running" : Laju > .05f ? "Walking" : "Look_Around"); anim.speed = Laju > .05f ? Laju / (lariKah ? KlipLari : KlipJalan) : 1; }
    }
    void LateUpdate() {
        // Beberapa klip Mixamo berpindah tempat di dalam klipnya (menangis 1,2 m): tahan titik tengah kedua kaki tetap di posisi pemain
        var kaki = anim.transform.InverseTransformPoint((kakiKiri.position + kakiKanan.position) / 2); anim.transform.localPosition = new Vector3(-kaki.x, 0, -kaki.z);
        // Bunyi langkah tepat saat kaki yang menumpu berganti; makin cepat makin keras, sama seperti yang didengar kucing
        var kiri = kakiKiri.position.y < kakiKanan.position.y; if (kiri != kiriDiBawah && !Melompat && Laju > .3f && Time.time - langkahLalu > .18f) { langkahLalu = Time.time; Suara.Main("langkah", Laju > 2.6f ? .28f : Laju > .9f ? .18f : .07f); } kiriDiBawah = kiri;
        lompatan.Terapkan(siap > 0, Melompat && siap <= 0, jatuh / dorongLompat, mendarat / LamaDarat, lompatLari);
        var r = Quaternion.Euler(pitch, yaw, 0); var mata = transform.position + Vector3.up * tinggiMata;
        // Kamera maju kalau ada dinding di antara kamera dan pemain
        var d = Physics.SphereCast(mata, .18f, r * Vector3.back, out var h, jarakKamera, ~(1 << gameObject.layer), QueryTriggerInteraction.Ignore) ? h.distance : jarakKamera;
        jarakKini = Mathf.Lerp(jarakKini, d, 1 - Mathf.Exp(-(d < jarakKini ? 25 : 5) * Time.deltaTime));
        pov = Mathf.MoveTowards(pov, OrangPertama ? 1 : 0, 4 * Time.deltaTime); var u = 1 - Mathf.SmoothStep(0, 1, pov);
        foreach (var t in tubuh) t.shadowCastingMode = u < .35f || jarakKini < .55f ? UnityEngine.Rendering.ShadowCastingMode.ShadowsOnly : UnityEngine.Rendering.ShadowCastingMode.On;
        var naik = .55f * Mathf.Clamp01(1 - jarakKini / 1.6f) * u;   // mepet tembok: kamera naik melewati kepala, bukan masuk ke rambut
        kamera.SetPositionAndRotation(mata + r * new Vector3(.25f, .1f, -jarakKini) * u + Vector3.up * naik, r * Quaternion.Euler(naik * 32, 0, 0));
    }
    public void GantiPandangan() => OrangPertama = !OrangPertama;
    public void Hadap(Vector3 titik) { var a = titik - transform.position; yaw = Mathf.Atan2(a.x, a.z) * Mathf.Rad2Deg; }
    /// Gerakan khusus sekali jalan (pusing, jongkok); pemain diam selama itu.
    public void Aksi(string nama, float mulai, float lama) { sibuk = lama; klip = nama; anim.speed = 1; anim.CrossFadeInFixedTime(nama, .3f, 0, mulai); }
    public void Mainkan(string nama) { if (klip == nama) return; klip = nama; anim.speed = 1; anim.CrossFadeInFixedTime(nama, .25f); }
    // Dorong kardus dan kaleng yang tertabrak
    void OnControllerColliderHit(ControllerColliderHit h) {
        var b = h.rigidbody; if (!b || b.isKinematic || h.normal.y > .5f) return;   // normal ke atas = sedang diinjak, bukan didorong
        var a = Vector3.ProjectOnPlane(-h.normal, Vector3.up).normalized * Laju; b.linearVelocity = new Vector3(a.x, b.linearVelocity.y, a.z);
    }
}
