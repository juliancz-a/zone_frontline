local function build_pad(shader, t_base)
	shader:begin("zftl_socket_pad", "zftl_socket_pad_empty")
		:fog(false)
		:zb(false, false)
		:dx10cullmode(2)
		:blend(true, blend.srcalpha, blend.invsrcalpha)
		:sorting(3, false)
	shader:dx10texture("s_position", "$user$position")
	shader:dx10sampler("smp_nofilter")
end

function normal(shader, t_base, t_second, t_detail)
	build_pad(shader, t_base)
end

function normal_hq(shader, t_base, t_second, t_detail)
	build_pad(shader, t_base)
end

