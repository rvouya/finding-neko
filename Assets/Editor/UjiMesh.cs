using System.IO; using System.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine;
/// Jumlah bagian mesh harus sama dengan jumlah bahan, kalau tidak bahan saling menimpa. Alat/unity.sh UjiMesh.Cek
public static class UjiMesh {
    public static void Cek() {
        EditorSceneManager.OpenScene("Assets/Adegan/Main.unity"); var salah = 0;
        foreach (var r in Object.FindObjectsByType<MeshRenderer>(FindObjectsInactive.Include)) { var m = r.GetComponent<MeshFilter>()?.sharedMesh; if (!m || m.subMeshCount == r.sharedMaterials.Length) continue; salah++; Debug.Log($"UKUR beda {r.name}: {m.subMeshCount} bagian, bahan {string.Join(",", r.sharedMaterials.Select(x => x ? x.name : "-"))}"); }
        Debug.Log($"UKUR mesh tidak cocok: {salah}"); EditorApplication.Exit(salah == 0 ? 0 : 4);
    }
}
