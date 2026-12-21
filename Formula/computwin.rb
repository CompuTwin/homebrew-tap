class Computwin < Formula
  desc "Model physical hardware and query connections for coding agents"
  homepage "https://computwin.org/"
  url "https://github.com/CompuTwin/computwin/releases/download/v0.2.0-preview.1/computwin-0.2.0-preview.1-aarch64-apple-darwin.tar.gz"
  version "0.2.0-preview.1"
  sha256 "464c44edd682c989fcb7a0fc0887e19fe194e2848864f44735574ddf4efec726"
  license any_of: ["MIT", "Apache-2.0"]

  depends_on arch: :arm64
  depends_on macos: :sonoma

  def install
    bin.install "bin/computwin"
    share.install "share/computwin"
    doc.install "licenses"
  end

  test do
    assert_equal "computwin #{version}", shell_output("#{bin}/computwin --version").strip
    board = pkgshare/"examples/designs/xiao-uart-cluster/design.v"
    system bin/"computwin", "build", board, "--require-checked", "-o", "board.graph"
    trace = shell_output("#{bin}/computwin trace board.graph --from carrier/host/tx1 --to 'carrier/sockets[1]/node/D7'")
    assert_match "rx_trace", trace
    assert_match "Hardware groups: 6", shell_output("#{bin}/computwin target brief board.graph")
    system bin/"computwin", "init", "fabric"
    system bin/"computwin", "validate", "fabric/design.v"
  end
end
