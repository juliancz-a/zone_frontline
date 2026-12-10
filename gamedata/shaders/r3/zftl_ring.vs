#include "common.h"
#include "skin.h"

struct v2p_zftl_ring
{
	float3 center_w : TEXCOORD0;
	float4 clip_p   : TEXCOORD1;
	float2 quad_dir : TEXCOORD2;
	float4 hpos     : SV_Position;
};

// 4-Quadrant Perimeter Ring Volume:
// Each zone spawns 4 proxies at center + 22.63m * quad_dir (N/W/S/E, rotated by 0/90/180/270 deg).
// Every quadrant keeps its own large AABB on the circle edge so close-zoom NEVER frustum-culls the ring!
v2p_zftl_ring _main(v_model v)
{
	v2p_zftl_ring o;
	float3 proxy_w  = mul(m_W, float4(0.0, 0.0, 0.0, 1.0)).xyz;
	float2 quad_dir = normalize(mul((float3x3)m_W, float3(0.0, 0.0, 1.0)).xz + float2(0.0, 1e-5));
	float3 center_w = float3(proxy_w.x - quad_dir.x * 22.63, proxy_w.y, proxy_w.z - quad_dir.y * 22.63);

	// Expand local volume around the quadrant proxy (26m x 32m x 26m covers the entire 90-deg arc cleanly)
	float3 dir = float3(
		v.P.x >= 0.0 ? 1.0 : -1.0,
		v.P.y >= 0.0 ? 1.0 : -1.0,
		v.P.z >= 0.0 ? 1.0 : -1.0
	);
	float3 world_p = proxy_w + dir * float3(26.0, 32.0, 26.0);
	float4 hpos    = mul(m_VP, float4(world_p, 1.0));
	o.center_w = center_w;
	o.clip_p   = hpos;
	o.quad_dir = quad_dir;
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

