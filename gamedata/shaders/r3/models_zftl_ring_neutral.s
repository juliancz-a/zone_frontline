local function build_ring(shader, t_base)
	shader:begin("zftl_ring", "zftl_ring_neutral")
		:fog(false)
		:zb(false, false)
		:dx10cullmode(cull_mode.front)
		:blend(true, blend.srcalpha, blend.invsrcalpha)
		:sorting(3, false)
	shader:dx10texture("s_position", "$user$position")
	shader:dx10sampler("smp_nofilter")
end

function normal(shader, t_base, t_second, t_detail)
	build_ring(shader, t_base)
end

function normal_hq(shader, t_base, t_second, t_detail)
	build_ring(shader, t_base)
end

