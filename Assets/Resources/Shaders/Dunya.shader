Shader "UstaDoner/Dunya" {
    Properties { _MainTex ("Doku", 2D) = "white" {} _Cutoff ("Kesim", Range(0,1)) = 0.4 _Glow ("Isima", Range(0,1)) = 0.06 }
    SubShader {
        Tags { "Queue"="AlphaTest" "RenderType"="TransparentCutout" }
        Cull Off
        CGPROGRAM
        #pragma surface surf Lambert alphatest:_Cutoff addshadow
        sampler2D _MainTex; half _Glow;
        struct Input { float2 uv_MainTex; };
        void surf (Input IN, inout SurfaceOutput o) {
            fixed4 c = tex2D(_MainTex, IN.uv_MainTex);
            o.Albedo = c.rgb; o.Emission = c.rgb * _Glow; o.Alpha = c.a;
        }
        ENDCG
    }
}
