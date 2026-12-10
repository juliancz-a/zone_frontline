local function build_s(shader, t_base)
	shader:begin("zftl_scale_075", "zftl_scale"):fog(true):zb(true, true):sorting(1, false)
	shader:dx10texture("s_base", t_base):dx10sampler("smp_base")
end
function normal(shader, t_base) build_s(shader, t_base) end
function normal_hq(shader, t_base) build_s(shader, t_base) end

