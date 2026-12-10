local function build_ghost(shader, t_base)
	shader:begin("zftl_rim", "zftl_ghost_bad")
		:fog(false)
		:zb(true, false)
		:blend(true, blend.srcalpha, blend.invsrcalpha)
		:sorting(3, false)
end

function normal(shader, t_base, t_second, t_detail) build_ghost(shader, t_base) end
function normal_hq(shader, t_base, t_second, t_detail) build_ghost(shader, t_base) end

