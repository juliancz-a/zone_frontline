#include "common.h"
#include "skin.h"

struct v2p_zftl_rim
{
	float2 tc0  : TEXCOORD0;
	float3 Nv   : TEXCOORD1;
	float3 Pv   : TEXCOORD2;
	float4 hpos : SV_Position;
};

v2p_zftl_rim _main(v_model v)
{
	v2p_zftl_rim o;
	float4 pos = v.P;

	o.hpos = mul(m_WVP, pos);
	o.tc0  = v.tc.xy;
	o.Nv   = normalize(mul((float3x3)m_WV, v.N));
	o.Pv   = mul(m_WV, pos);
	return o;
}

#if defined(SKIN_0)
v2p_zftl_rim main(v_model_skinned_0 v) { return _main(skinning_0(v)); }
#elif defined(SKIN_1)
v2p_zftl_rim main(v_model_skinned_1 v) { return _main(skinning_1(v)); }
#elif defined(SKIN_2)
v2p_zftl_rim main(v_model_skinned_2 v) { return _main(skinning_2(v)); }
#elif defined(SKIN_3)
v2p_zftl_rim main(v_model_skinned_3 v) { return _main(skinning_3(v)); }
#elif defined(SKIN_4)
v2p_zftl_rim main(v_model_skinned_4 v) { return _main(skinning_4(v)); }
#else
v2p_zftl_rim main(v_model v) { return _main(v); }
#endif
