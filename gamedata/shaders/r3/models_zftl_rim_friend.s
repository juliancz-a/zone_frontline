local function build_rim(shader, t_base)
	-- Pass 1: Visible body (normal depth test <=, writes depth, textured)
	shader:begin("zftl_rim", "zftl_rim_vis")
		:fog(true)
		:zb(true, true)
		:dx10zfunc(cmp_func.lessequal)
		:sorting(2, false)
	shader:dx10texture("s_base", t_base)
	shader:dx10sampler("smp_base")

	-- Pass 2: Occluded 3D Fresnel Rim (depth-fail: GREATER, no depth write, alpha blend)
	shader:begin("zftl_rim", "zftl_rim_friend")
		:fog(false)
		:zb(true, false)
		:dx10zfunc(cmp_func.greater)
		:blend(true, blend.srcalpha, blend.invsrcalpha)
		:sorting(3, false)
end

function normal(shader, t_base, t_second, t_detail)
	build_rim(shader, t_base)
end

function normal_hq(shader, t_base, t_second, t_detail)
	build_rim(shader, t_base)
end
