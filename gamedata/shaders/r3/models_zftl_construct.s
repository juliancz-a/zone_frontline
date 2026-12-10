local function build_construct(shader, t_base)
	shader:begin("zftl_rim", "zftl_construct")
		:fog(true)
		:zb(true, true)
		:blend(true, blend.srcalpha, blend.invsrcalpha)
		:sorting(2, false)
	shader:dx10texture("s_base", t_base)
	shader:dx10sampler("smp_base")
end

function normal(shader, t_base, t_second, t_detail) build_construct(shader, t_base) end
function normal_hq(shader, t_base, t_second, t_detail) build_construct(shader, t_base) end

