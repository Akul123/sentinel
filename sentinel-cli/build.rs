fn main() {
    let obj = "../target/bpf/sentinel.bpf.o";
    println!("cargo:rerun-if-changed={obj}");
    println!("cargo:rerun-if-changed=../sentinel-ebpf");
    let out = std::path::PathBuf::from(std::env::var_os("OUT_DIR").unwrap());
    libbpf_cargo::SkeletonBuilder::new()
        .obj(obj)
        .generate(out.join("sentinel.skel.rs"))
        .expect("generate BPF skeleton");
}