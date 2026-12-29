using System.Linq; using UnityEditor; using UnityEngine;
/// Aturan impor otomatis untuk semua model dari Blender di Assets/Model.
public class Impor : AssetPostprocessor {
    static readonly string[] Ulang = { "Walking", "Running", "Sad_Walk", "Look_Around", "Looking_Around", "Dizzy_Idle", "Driving", "Sitting_Laughing", "Sitting_Disbelief" };
    public override uint GetVersion() => 5;   // naikkan kalau aturan di bawah berubah, supaya model diimpor ulang
    bool Milik => assetPath.StartsWith("Assets/Model/");
    void OnPreprocessModel() {
        if (!Milik) return; var m = (ModelImporter)assetImporter; m.materialImportMode = assetPath.EndsWith("kota.fbx") || assetPath.EndsWith("barang.fbx") || assetPath.EndsWith("toko.fbx") || assetPath.EndsWith("kucing.fbx") ? ModelImporterMaterialImportMode.ImportViaMaterialDescription : ModelImporterMaterialImportMode.None;   // kota: nama bahan dipakai Rakit
        if (assetPath.EndsWith("tokoh.fbx")) { m.animationType = ModelImporterAnimationType.Generic; m.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel; m.motionNodeName = "rig_tokoh/mixamorig:Hips"; }
        else if (assetPath.EndsWith("kucing.fbx")) { m.animationType = ModelImporterAnimationType.Generic; m.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel; m.animationCompression = ModelImporterAnimationCompression.Optimal; }
        else { m.bakeAxisConversion = true; m.importAnimation = false; m.animationType = ModelImporterAnimationType.None; }
    }
    /// Perbaikan mesh kota tanpa ekspor ulang. Titik dihitung relatif terhadap bendanya, sumbu Unity (x, tinggi, dalam).
    void OnPostprocessModel(GameObject g) {
        if (!assetPath.EndsWith("kota.fbx")) return;
        foreach (var f in g.GetComponentsInChildren<MeshFilter>()) {
            var m = f.sharedMesh; var v = m.vertices.Select(q => f.transform.TransformVector(q)).ToArray();
            if (f.name == "jalan__0") {   // cat jalan tadinya bernormal halus sehingga bergradasi seperti pipa: ratakan
                var n = m.normals; var bahan = f.GetComponent<MeshRenderer>().sharedMaterials; for (var s = 0; s < m.subMeshCount; s++) if (bahan[s].name.StartsWith("jalan_marka")) foreach (var i in m.GetTriangles(s)) n[i] = f.transform.InverseTransformDirection(Vector3.up); m.normals = n; m.RecalculateTangents();
            }
            if (f.name.StartsWith("BGN_awning_biru")) {   // atap kainnya kosong di bawah: teruskan keempat dinding sampai ke kain
                Vector3 Ke(Vector3 q) => new(Mathf.Sign(q.x) * 2.7f, q.y < 0 ? 1.55f : 3.24f, Mathf.Sign(q.z) * 1.8f); bool Sudut(int i) => Mathf.Abs(Mathf.Abs(v[i].x) - 2.69f) < .02f && Mathf.Abs(Mathf.Abs(v[i].y) - 1.58f) < .02f && Mathf.Abs(Mathf.Abs(v[i].z) - 1.79f) < .02f;
                var p = m.vertices.ToList(); var nr = m.normals.ToList(); var uv = m.uv.ToList(); var tg = m.tangents.ToList(); var tambah = 0;
                for (var s = 0; s < m.subMeshCount; s++) {
                    var t = m.GetTriangles(s).ToList(); var asal = t.Count;
                    for (var i = 0; i < asal; i += 3) { var tri = new[] { t[i], t[i + 1], t[i + 2] }; if (!tri.All(Sudut)) continue; var c = Vector3.Cross(v[tri[1]] - v[tri[0]], v[tri[2]] - v[tri[0]]); if (c.magnitude < 3 || Mathf.Abs(c.normalized.y) > .1f) continue; tambah++; foreach (var q in tri) { t.Add(p.Count); p.Add(f.transform.InverseTransformVector(Ke(v[q]))); nr.Add(nr[q]); uv.Add(uv[q]); if (tg.Count > 0) tg.Add(tg[q]); } }
                    if (t.Count > asal) { m.SetVertices(p); m.SetNormals(nr); m.SetUVs(0, uv); if (tg.Count > 0) m.SetTangents(tg); m.SetTriangles(t, s); }
                }
                m.RecalculateBounds(); Debug.Log($"UKUR {f.name} dinding atas {tambah} segitiga");
            }
            if (f.name.StartsWith("BGN_lawson")) {   // buang rak kotak polos dan poster kosong: diganti toko.fbx
                bool Isi(int i) { var (x, y, z) = (Mathf.Abs(v[i].x), v[i].z + 2.75f, v[i].y + 5.35f);   // titik asal gedung ada di tengah lantai atasnya
                    return x < 3.96f && y > .19f && y < 4.7f && z > .1f && z < 2.66f || x < 3.7f && y > .08f && y < .1f && z > 1.03f && z < 1.67f; }
                var buang = 0; for (var s = 0; s < m.subMeshCount; s++) { var t = m.GetTriangles(s); var sisa = new System.Collections.Generic.List<int>(); for (var i = 0; i < t.Length; i += 3) if (Isi(t[i]) && Isi(t[i + 1]) && Isi(t[i + 2])) buang++; else { sisa.Add(t[i]); sisa.Add(t[i + 1]); sisa.Add(t[i + 2]); } m.SetTriangles(sisa, s); }
                Debug.Log($"UKUR {f.name} segitiga dibuang {buang} batas {v.Aggregate(Vector3.Min)} {v.Aggregate(Vector3.Max)}");
            }
        }
    }
    void OnPreprocessTexture() { if (assetPath.StartsWith("Assets/Gambar/") && assetPath.EndsWith(".png")) { var t = (TextureImporter)assetImporter; t.textureType = TextureImporterType.Sprite; t.spriteImportMode = SpriteImportMode.Single; t.alphaIsTransparency = true; t.wrapMode = TextureWrapMode.Clamp; if (assetPath.EndsWith("/persona.png")) t.spriteBorder = new Vector4(56, 0, 56, 0); } }
    void OnPreprocessAnimation() {
        if (!Milik) return; var m = (ModelImporter)assetImporter; var k = m.defaultClipAnimations;
        foreach (var c in k) { c.name = c.takeName.Split('|').Last().Replace("M_", ""); c.loopTime = assetPath.EndsWith("kucing.fbx") || Ulang.Contains(c.name); c.lockRootRotation = c.lockRootHeightY = true; c.keepOriginalOrientation = c.keepOriginalPositionY = true; c.lockRootPositionXZ = c.name != "Walking" && c.name != "Sad_Walk" && c.name != "Running"; c.keepOriginalPositionXZ = true; }
        m.clipAnimations = k;
    }
}
