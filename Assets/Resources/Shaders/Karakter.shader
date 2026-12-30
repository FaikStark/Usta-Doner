Shader "UstaDoner/Karakter" {
    Properties { _MainTex ("Doku", 2D) = "white" {} _Cutoff ("Kesim", Range(0,1)) = 0.45 }
    SubShader {
        Tags { "Queue"="AlphaTest" "RenderType"="TransparentCutout" }
        Cull Off
        CGPROGRAM
        #pragma surface surf Lambert alphatest:_Cutoff addshadow
        sampler2D _MainTex;
        struct Input { float2 uv_MainTex; };
        void surf (Input IN, inout SurfaceOutput o) {
            fixed4 c = tex2D(_MainTex, IN.uv_MainTex);
            o.Albedo = c.rgb * 0.5; o.Emission = c.rgb * 0.45; o.Alpha = c.a;
        }
        ENDCG
    }
}
