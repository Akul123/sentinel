CLANG ?= clang
BPFTOOL ?= bpftool

CLANG ?= clang
BPFTOOL ?= bpftool

BPF_SRC  := sentinel-ebpf/sentinel.bpf.c
BPF_HDRS := sentinel-ebpf/common.h \
			sentinel-ebpf/ipv4.h \
			sentinel-ebpf/ipv6.h
BPF_OBJ  := target/bpf/sentinel.bpf.o
BPF_CFLAGS := -O2 -g -target bpf \
              -I/usr/include/$(shell uname -m)-linux-gnu \
              -Wall -Wextra

$(BPF_OBJ): $(BPF_SRC) $(BPF_HDRS)
	mkdir -p $(dir $@)
	$(CLANG) $(BPF_CFLAGS) -c $< -o $@

.PHONY: all build ebpf userspace test integration inspect clean

all: build

build: userspace

ebpf: $(BPF_OBJ)

userspace: ebpf
	cargo build --release

test:
	cargo test -p sentinel-common

integration: build
	sudo python3 tests/netns.py

inspect: ebpf
	llvm-objdump -S $(BPF_OBJ)

clean:
	cargo clean
	rm -rf target/bpf/*
