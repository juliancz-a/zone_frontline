#include "common.h"
#include "skin.h"

struct v2p_zftl_ring
{
	float3 center_w : TEXCOORD0;
	float4 clip_p   : TEXCOORD1;
	float4 hpos     : SV_Position;
};

// Expands a lightweight proxy mesh into a 36m-radius x 16m-tall bounding volume
// around the zone/base center so the pixel shader projects a crisp, slope-conforming
// terrain ring using $user$position (zero conflict with heatvision.ps shader_params!).
v2p_zftl_ring _main(v_model v)
{
	v2p_zftl_ring o;
	float3 center_w = mul(m_W, float4(0.0, 0.0, 0.0, 1.0)).xyz;
	// Sign-normalize local vertex direction into a clean bounding box of half-extents (36m, 14m, 36m)
	float3 dir = float3(
		v.P.x >= 0.0 ? 1.0 : -1.0,
		v.P.y >= 0.0 ? 1.0 : -1.0,
		v.P.z >= 0.0 ? 1.0 : -1.0
	);
	float3 world_p = center_w + dir * float3(36.0, 14.0, 36.0);
	float4 hpos    = mul(m_VP, float4(world_p, 1.0));
	o.center_w = center_w;
	o.clip_p   = hpos;
	o.hpos     = hpos;
	return o;
}

#if defined(SKIN_0)
v2p_zftl_ring main(v_model_skinned_0 v) { return _main(skinning_0(v)); }
#elif defined(SKIN_1)
v2p_zftl_ring main(v_model_skinned_1 v) { return _main(skinning_1(v)); }
#elif defined(SKIN_2)
v2p_zftl_ring main(v_model_skinned_2 v) { return _main(skinning_2(v)); }
#elif defined(SKIN_3)
v2p_zftl_ring main(v_model_skinned_3 v) { return _main(skinning_3(v)); }
#elif defined(SKIN_4)
v2p_zftl_ring main(v_model_skinned_4 v) { return _main(skinning_4(v)); }
#else
v2p_zftl_ring main(v_model v) { return _main(v); }
#endif

