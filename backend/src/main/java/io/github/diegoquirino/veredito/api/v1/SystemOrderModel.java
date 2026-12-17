package io.github.diegoquirino.veredito.api.v1;

import io.swagger.v3.oas.annotations.media.Schema;
import java.util.List;
import org.springframework.hateoas.RepresentationModel;

@Schema(name = "SystemOrder", description = "Administrator order of systems for next-task selection (spec 051).")
public class SystemOrderModel extends RepresentationModel<SystemOrderModel> {

    private final List<String> systems;

    public SystemOrderModel(List<String> systems) {
        this.systems = systems == null ? List.of() : List.copyOf(systems);
    }

    public List<String> getSystems() {
        return systems;
    }
}
