#include "common.h"
#include "skin.h"

struct v2p_zftl_socket
{
	float3 center_w : TEXCOORD0;
	float4 clip_p   : TEXCOORD1;
	float2 fwd_xz   : TEXCOORD2;
	float4 hpos     : SV_Position;
};

// Terrain-projected rotated square socket pad volume (covers 7.2m x 7.2m pad cleanly at all zooms)
v2p_zftl_socket _main(v_model v)
{
	v2p_zftl_socket o;
	float3 center_w = mul(m_W, float4(0.0, 0.0, 0.0, 1.0)).xyz;
	float2 fwd_xz   = normalize(mul((float3x3)m_W, float3(0.0, 0.0, 1.0)).xz + float2(0.0, 1e-5));

	float3 dir = float3(
		v.P.x >= 0.0 ? 1.0 : -1.0,
		v.P.y >= 0.5 ? 1.0 : -1.0,
		v.P.z >= 0.0 ? 1.0 : -1.0
	);
	float3 local_p = dir * float3(7.5, 5.5, 7.5);
	float3 world_p = mul(m_W, float4(local_p, 1.0)).xyz;
	float4 hpos    = mul(m_VP, float4(world_p, 1.0));

	o.center_w = center_w;
	o.clip_p   = hpos;
	o.fwd_xz   = fwd_xz;
	o.hpos     = hpos;
	return o;
}

#if defined(SKIN_0)
v2p_zftl_socket main(v_model_skinned_0 v) { return _main(skinning_0(v)); }
#elif defined(SKIN_1)
v2p_zftl_socket main(v_model_skinned_1 v) { return _main(skinning_1(v)); }
#elif defined(SKIN_2)
v2p_zftl_socket main(v_model_skinned_2 v) { return _main(skinning_2(v)); }
#elif defined(SKIN_3)
v2p_zftl_socket main(v_model_skinned_3 v) { return _main(skinning_3(v)); }
#elif defined(SKIN_4)
v2p_zftl_socket main(v_model_skinned_4 v) { return _main(skinning_4(v)); }
#else
v2p_zftl_socket main(v_model v) { return _main(v); }
#endif
