import std.net.IPAddress
import std.fs.File

class IpUtil {

    /*
    Validate IPv4 and IPv6 addresses and report the local Linux hostname for the IPv4 wildcard address.
    */

    public static func is_valid_ipv4(ip_address: String): Bool {
        /*
        Check if the given IP address is a valid IPv4 address.
        :param ip_address: String, the IP address to check
        :return: Bool, true if the IP address is valid, false otherwise
        >>> IpUtil.is_valid_ipv4('192.168.0.123')
        true
        >>> IpUtil.is_valid_ipv4('256.0.0.0')
        false

        */
        
    }

    public static func is_valid_ipv6(ip_address: String): Bool {
        /*
        Check if the given IP address is a valid IPv6 address.
        :param ip_address:String, the IP address to check
        :return:Bool, true if the IP address is valid, false otherwise
        >>> IpUtil.is_valid_ipv6('2001:0db8:85a3:0000:0000:8a2e:0370:7334')
        true
        >>> IpUtil.is_valid_ipv6('2001:0db8:85a3:::8a2e:0370:7334')
        false

        */
        
    }

    public static func get_hostname(ip_address: String): Option<String> {
        /*
        Return the local Linux hostname only for the exact input "0.0.0.0".
        Read /proc/sys/kernel/hostname and remove the final newline.
        Return None for every other input, including loopback, IPv6 and invalid addresses.
        Do not perform DNS lookups.
        >>> IpUtil.get_hostname('110.242.68.3')
        None
        >>> IpUtil.get_hostname('10.0.0.1')
        None
        */
        
    }
}

