import socket
from pathlib import Path


class IpUtil:
    """
    Validate IPv4 and IPv6 addresses and report the local Linux hostname for the IPv4 wildcard address.
    """


    @staticmethod
    def is_valid_ipv4(ip_address):
        """
        Check if the given IP address is a valid IPv4 address.
        :param ip_address: string, the IP address to check
        :return: bool, True if the IP address is valid, False otherwise
        >>> IpUtil.is_valid_ipv4('192.168.0.123')
        True
        >>> IpUtil.is_valid_ipv4('256.0.0.0')
        False

        """

    @staticmethod
    def is_valid_ipv6(ip_address):
        """
        Check if the given IP address is a valid IPv6 address.
        :param ip_address:string, the IP address to check
        :return:bool, True if the IP address is valid, False otherwise
        >>> IpUtil.is_valid_ipv6('2001:0db8:85a3:0000:0000:8a2e:0370:7334')
        True
        >>> IpUtil.is_valid_ipv6('2001:0db8:85a3:::8a2e:0370:7334')
        False

        """


    @staticmethod
    def get_hostname(ip_address):
        """
        Return the local Linux hostname only for the exact input "0.0.0.0".
        Read /proc/sys/kernel/hostname and remove the final newline.
        Return None for every other input, including loopback, IPv6 and invalid addresses.
        Do not perform DNS lookups.
        >>> IpUtil.get_hostname('110.242.68.3')
        None
        >>> IpUtil.get_hostname('10.0.0.1')
        None
        """