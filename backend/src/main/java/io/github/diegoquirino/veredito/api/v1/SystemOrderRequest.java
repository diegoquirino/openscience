package io.github.diegoquirino.veredito.api.v1;

import java.util.List;

/** PUT body for {@code /api/v1/administrator/system-order}. */
public record SystemOrderRequest(List<String> systems) {}
