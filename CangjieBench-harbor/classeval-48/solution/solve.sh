#!/usr/bin/env bash

set -euo pipefail

cat > /workspace/main.cj <<'__CANGJIEBENCH_CLASSEVAL_SOLUTION__'
import std.net.IPAddress
import std.fs.File

class IpUtil {

    public static func is_valid_ipv4(ip_address: String): Bool {
        let ip = IPAddress.tryParse(ip_address)
        if (ip == None) {
            return false
        }
        let ip_ = ip ?? IPAddress.parse("")
        if (ip_.isIPv4()) {
            return true
        } else {
            return false
        }
    }

    public static func is_valid_ipv6(ip_address: String): Bool {
        let ip = IPAddress.tryParse(ip_address)
        if (ip == None) {
            return false
        }
        let ip_ = ip ?? IPAddress.parse("")
        if (ip_.isIPv6()) {
            return true
        } else {
            return false
        }
    }

    public static func get_hostname(ip_address: String): Option<String> {
        if (ip_address != "0.0.0.0") {
            return None
        }
        let name = String.fromUtf8(File.readFrom("/proc/sys/kernel/hostname"))
        return name.removeSuffix("\n")
    }
}
__CANGJIEBENCH_CLASSEVAL_SOLUTION__
