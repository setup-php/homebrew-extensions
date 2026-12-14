"""Native host images and routing labels for the managed Homebrew pools."""
import re

from runner_pool import validate_host

TARGET = 'shivammathur/homebrew-extensions'
HOST_LIMITS = {'namespace': 12, 'blacksmith': 40}
PROFILES = {
    'macos15': {
        'prefix': 'runner-pool-hb-macos15-', 'arch': 'arm64', 'platform': 'macos-15-arm64',
        'images': {
            'blacksmith': 'blacksmith-6vcpu-macos-15',
            'namespace': 'nscloud-macos-sequoia-stable-arm64-4x7',
        },
        'labels': ('macos-15', 'macos-15-arm64'), 'system': 'macOS',
        'workflow': 'managed-runner.yml',
    },
    'macos26': {
        'prefix': 'runner-pool-hb-macos26-', 'arch': 'arm64', 'platform': 'macos-26',
        'images': {
            'blacksmith': 'blacksmith-6vcpu-macos-26',
            'namespace': 'nscloud-macos-tahoe-arm64-4x7',
        },
        'labels': ('macos-26', 'macos-26-arm64'), 'system': 'macOS',
        'workflow': 'managed-runner.yml',
    },
    'xcode27': {
        'prefix': 'runner-pool-hb-xcode27-', 'arch': 'arm64', 'platform': 'xcode-27',
        'images': {
            'blacksmith': 'blacksmith-6vcpu-macos-27',
            'namespace': 'nscloud-macos-goldengate-arm64-4x7',
        },
        'labels': ('xcode-27', 'macos-27', 'macos-27-arm64'), 'system': 'macOS',
        'workflow': 'managed-runner.yml',
    },
}

# Match the native OS even when the job runs in a container. Ubuntu 22.04 x64
# and ubuntu-latest (24.04 x64) draw from the same x64 capacity budget.
LINUX_LIMIT = 60
for key, label, platform, arch, namespace, blacksmith in (
    ('linux-x64', 'ubuntu-latest', 'ubuntu-latest', 'x64',
     'nscloud-ubuntu-24.04-amd64-16x32', 'blacksmith-4vcpu-ubuntu-2404'),
    ('linux22-x64', 'ubuntu-22.04', 'ubuntu-22.04', 'x64',
     'nscloud-ubuntu-22.04-amd64-16x32', 'blacksmith-4vcpu-ubuntu-2204'),
    ('linux-arm64', 'ubuntu-22.04-arm', 'ubuntu-22.04', 'arm64',
     'nscloud-ubuntu-22.04-arm64-16x32', 'blacksmith-4vcpu-ubuntu-2204-arm'),
):
    PROFILES[key] = {
        'prefix': f'runner-pool-hb-{key}-', 'arch': arch, 'platform': platform,
        'images': {'namespace': namespace, 'blacksmith': blacksmith},
        'labels': (label,), 'system': 'Linux', 'workflow': 'managed-runner.yml',
    }


def capacity_group(key):
    profile = PROFILES[key]
    return 'macos' if profile['system'] == 'macOS' else profile['arch']


def slot_limit(key, provider):
    return HOST_LIMITS[provider] if capacity_group(key) == 'macos' else LINUX_LIMIT


def identify(name):
    for key, profile in PROFILES.items():
        match = re.fullmatch(profile['prefix'] + r'(?:(blacksmith|namespace)-)?s([1-9][0-9]?)-[0-9]{8}-[0-9]{6}-[a-f0-9]{6}', name)
        if match:
            provider, slot = match.groups()
            # Existing names without a provider were launched on Namespace.
            if int(slot) <= slot_limit(key, provider or 'namespace'):
                return key, provider, int(slot)
    return None


def labels(key):
    profile = PROFILES[key]
    return ['self-hosted', profile['system'], 'X64' if profile['arch'] == 'x64' else 'ARM64', *profile['labels']]


def validate(key, system, machine, version):
    profile = PROFILES[key]
    validate_host(profile['platform'], profile['arch'], system, machine, version)
