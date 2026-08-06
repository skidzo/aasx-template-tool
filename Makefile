DOTNET ?= dotnet
SOLUTION := AasxTemplateTool.sln

.PHONY: restore build test verify

restore:
	$(DOTNET) restore $(SOLUTION)

build: restore
	$(DOTNET) build $(SOLUTION) --no-restore --configuration Release

test: build
	$(DOTNET) test $(SOLUTION) --no-build --configuration Release

verify: test
