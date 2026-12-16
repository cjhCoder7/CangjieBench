FROM cjhcoder7/cangjiebench:latest

ENV CANGJIE_VERSION=1.2.1 CANGJIE_HOME=/opt/cangjie/1.2.1/cangjie
ENV PATH="${CANGJIE_HOME}/bin:${CANGJIE_HOME}/tools/bin:${PATH}" \
    LD_LIBRARY_PATH="/opt/cangjie/1.2.1/stdx:${CANGJIE_HOME}/runtime/lib/linux_x86_64_cjnative:${CANGJIE_HOME}/runtime/lib/linux_x86_64_llvm:${CANGJIE_HOME}/tools/lib"
RUN cjc -v

WORKDIR /workspace
COPY main.cj /workspace/main.cj
