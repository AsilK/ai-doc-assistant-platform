FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
WORKDIR /src

# Copy csproj files and restore
COPY ["DocumentAdviser.Api/DocumentAdviser.Api.csproj", "DocumentAdviser.Api/"]
COPY ["DocumentAdviser.Core/DocumentAdviser.Core.csproj", "DocumentAdviser.Core/"]
RUN dotnet restore "DocumentAdviser.Api/DocumentAdviser.Api.csproj"

# Copy remaining files
COPY . .
WORKDIR "/src/DocumentAdviser.Api"
RUN dotnet build "DocumentAdviser.Api.csproj" -c Release -o /app/build

FROM build AS publish
RUN dotnet publish "DocumentAdviser.Api.csproj" -c Release -o /app/publish

FROM mcr.microsoft.com/dotnet/aspnet:8.0 AS final
WORKDIR /app
COPY --from=publish /app/publish .
ENTRYPOINT ["dotnet", "DocumentAdviser.Api.dll"]
