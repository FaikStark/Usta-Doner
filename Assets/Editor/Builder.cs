using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace UstaDoner.EditorTools
{
    public static class Builder
    {
        static void ImportModels()
        {
            AssetDatabase.Refresh();
            foreach (var guid in AssetDatabase.FindAssets("t:Model", new[] { "Assets/Resources/Models" }))
            {
                var path = AssetDatabase.GUIDToAssetPath(guid);
                var importer = AssetImporter.GetAtPath(path) as ModelImporter;
                if (importer == null) continue;
                importer.materialImportMode = ModelImporterMaterialImportMode.None;
                importer.importAnimation = false;
                importer.animationType = ModelImporterAnimationType.None;
                importer.SaveAndReimport();
            }
            // karakter ve mahalle dokulari
            foreach (var guid in AssetDatabase.FindAssets("t:Texture2D", new[] { "Assets/Resources/Char", "Assets/Resources/Tex/tr" }))
            {
                var path = AssetDatabase.GUIDToAssetPath(guid);
                var importer = AssetImporter.GetAtPath(path) as TextureImporter;
                if (importer == null) continue;
                bool person = path.Contains("/Char/");
                importer.wrapMode = person ? TextureWrapMode.Clamp : TextureWrapMode.Repeat;
                importer.maxTextureSize = person ? 2048 : 512;
                importer.textureCompression = TextureImporterCompression.CompressedHQ;
                importer.mipMapsPreserveCoverage = true;
                importer.alphaTestReferenceValue = 0.45f;
                importer.anisoLevel = 4;
                importer.SaveAndReimport();
            }
        }

        [MenuItem("Usta Döner/APK Derle")]
        public static void Android()
        {
            Directory.CreateDirectory("Assets/Resources");
            Directory.CreateDirectory("Assets/Scenes");
            ImportModels();
            // Standard shader build'e girsin diye temel materyal asset olarak uretilir.
            if (AssetDatabase.LoadAssetAtPath<Material>("Assets/Resources/Base.mat") == null)
                AssetDatabase.CreateAsset(new Material(Shader.Find("Standard")), "Assets/Resources/Base.mat");

            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            new GameObject("Game").AddComponent<Game>();
            EditorSceneManager.SaveScene(scene, "Assets/Scenes/Main.unity");
            AssetDatabase.SaveAssets();

            PlayerSettings.companyName = "FaikStark";
            PlayerSettings.productName = "Usta Döner";
            PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Android, "com.faikstark.ustadoner");
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
            var icon = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Icon.png");
            PlayerSettings.SetIcons(NamedBuildTarget.Unknown, new[] { icon }, IconKind.Any);

            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = new[] { "Assets/Scenes/Main.unity" },
                locationPathName = "Builds/UstaDoner.apk",
                target = BuildTarget.Android
            });
            if (report.summary.result != BuildResult.Succeeded)
                throw new System.Exception("APK derlemesi basarisiz: " + report.summary.result);
        }
    }
}
