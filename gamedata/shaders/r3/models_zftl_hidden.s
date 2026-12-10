local function build_hidden(shader, t_base)
	-- Discards all pixels of Fog-of-War hidden enemy units & building props (zero vanilla overwrites!)
	shader:begin("zftl_hidden", "zftl_hidden")
		:fog(false)
		:zb(false, false)
		:sorting(3, false)
end

function normal(shader, t_base, t_second, t_detail)
	build_hidden(shader, t_base)
end

function normal_hq(shader, t_base, t_second, t_detail)
	build_hidden(shader, t_base)
end

