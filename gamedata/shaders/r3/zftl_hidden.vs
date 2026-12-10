#include "common.h"
#include "skin.h"

struct v2p_zftl_hidden
{
	float4 hpos : SV_Position;
};

v2p_zftl_hidden _main(v_model v)
{
	v2p_zftl_hidden o;
	// Collapse all triangles behind near plane so Fog-of-War hidden enemies draw 0 pixels
	o.hpos = float4(0.0, 0.0, -2.0, 1.0);
	return o;
}

#if defined(SKIN_0)
v2p_zftl_hidden main(v_model_skinned_0 v) { return _main(skinning_0(v)); }
#elif defined(SKIN_1)
v2p_zftl_hidden main(v_model_skinned_1 v) { return _main(skinning_1(v)); }
#elif defined(SKIN_2)
v2p_zftl_hidden main(v_model_skinned_2 v) { return _main(skinning_2(v)); }
#elif defined(SKIN_3)
v2p_zftl_hidden main(v_model_skinned_3 v) { return _main(skinning_3(v)); }
#elif defined(SKIN_4)
v2p_zftl_hidden main(v_model_skinned_4 v) { return _main(skinning_4(v)); }
#else
v2p_zftl_hidden main(v_model v) { return _main(v); }
#endif

