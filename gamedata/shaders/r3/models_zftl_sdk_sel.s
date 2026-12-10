local function build_sel(shader, t_base)
	shader:begin("zftl_rim", "zftl_sdk_sel"):fog(false):zb(true, true):sorting(2, false)
	shader:dx10texture("s_base", t_base):dx10sampler("smp_base")
end
function normal(shader, t_base) build_sel(shader, t_base) end
function normal_hq(shader, t_base) build_sel(shader, t_base) end

